"""WebGL test in a disposable offline profile on a private Xvfb display."""
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess as sp
import time
from workspace import launch,uses_agx


def run(backend,mode='',nested=False):
    if not os.getenv('J210_NESTED' if nested else 'J210_VIRTUAL') or os.environ['DISPLAY']==':0':
        raise ValueError('requires isolated display')
    suffix='-'+mode if mode else ''
    profile=Path.cwd()/('profile-'+backend+suffix)
    profile.mkdir(mode=0o700)
    (profile/'user.js').write_text('''user_pref("browser.shell.checkDefaultBrowser",false);
user_pref("browser.aboutwelcome.enabled",false);
user_pref("browser.startup.homepage_override.mstone","ignore");
user_pref("datareporting.policy.dataSubmissionEnabled",false);
user_pref("toolkit.telemetry.enabled",false);
user_pref("browser.sessionstore.resume_from_crash",false);
''')
    env=dict(os.environ,LC_ALL='C.UTF-8',MOZ_CRASHREPORTER_DISABLE='1',
             XDG_CACHE_HOME=str(profile/'cache'),HOME=str(Path.home()))
    # Match the scoped J210 launcher. Never apply the override to the CPU control.
    if backend=='agx':
        env['MESA_GLES_VERSION_OVERRIDE']='3.0'
        with (profile/'user.js').open('a') as f:
            f.write('user_pref("webgl.enable-webgl2",false);\n')
    if backend=='cpu':
        env.pop('MESA_GLES_VERSION_OVERRIDE',None)
        env['LIBGL_ALWAYS_SOFTWARE']='1'
    width,height=(760,520) if nested else (810,630)
    cmd=(launch if backend=='agx' and not nested else [])+['firefox-esr','-no-remote','-new-instance','-offline','-profile',str(profile),
                '-width',str(width),'-height',str(height),Path(__file__).resolve().with_name('webgl.html').as_uri()+('#'+mode if mode else '')]
    p=sp.Popen(cmd,env=env,stderr=sp.DEVNULL,stdout=sp.DEVNULL,start_new_session=True)
    samples=set()
    counts=[]
    driver=False
    try:
        for _ in range(34):
            time.sleep(.35)
            if p.poll() is not None:
                break
            tree=sp.check_output(['xwininfo','-root','-tree'],env=env,text=True,timeout=2)
            driver |= uses_agx(p) and 'libvulkan_asahi.so' in Path(f'/proc/{p.pid}/maps').read_text()
            failed=re.search(r'"J210-failed-(\d+)([a-z0-9-]*)',tree)
            if failed:
                return dict(agx_open=driver,verified=int(failed.group(1)),error='webgl_check_failed',detail=failed.group(2))
            match=re.search(r'(0x[0-9a-f]+) "J210-ok-(\d+).*'+f'{width}x{height}',tree)
            if not match:
                continue
            # Leave enough time for 120 draws even under heavier compositor load.
            if int(match.group(2))<120 and len(counts)==5:
                continue
            counts.append(int(match.group(2)))
            # Exclude chrome and the changing title from the sample.
            pixels=sp.check_output(['xwd','-id',match.group(1),'-silent'],env=env,timeout=3)[-width*height*4:]
            if len(pixels)!=width*height*4:
                break
            samples.add(hashlib.sha256(pixels[4*width*210:4*width*365]).digest())
            if len(counts)>=6:
                break
        return dict(agx_open=driver,verified=max(counts,default=0),
                    changing=len(samples),samples=len(counts),gles_override=env.get('MESA_GLES_VERSION_OVERRIDE'),display='Xephyr' if nested else 'Xvfb')
    finally:
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGTERM)
            try:
                p.wait(timeout=5)
            except sp.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()


if __name__=='__main__':
    import sys
    if (len(sys.argv) not in (2,3) or sys.argv[1] not in ('cpu','agx')
            or len(sys.argv)==3 and sys.argv[2] not in ('--compose','--detached','--rebind','--slot0','--slot1')):
        raise SystemExit(2)
    print(json.dumps(run(sys.argv[1],sys.argv[2][2:] if len(sys.argv)==3 else '')))
