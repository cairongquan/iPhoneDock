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


def run(backend,compose=False):
    if not os.getenv('J210_VIRTUAL') or os.environ['DISPLAY']==':0':
        raise ValueError('requires isolated display')
    suffix='-compose' if compose else ''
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
    if backend=='cpu':
        env['LIBGL_ALWAYS_SOFTWARE']='1'
    cmd=(launch if backend=='agx' else [])+['firefox-esr','-no-remote','-new-instance','-offline','-profile',str(profile),
                '-width','810','-height','630',Path('webgl.html').resolve().as_uri()+('#compose' if compose else '')]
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
            failed=re.search(r'"J210-failed-(\d+)',tree)
            if failed:
                return dict(agx_open=driver,verified=int(failed.group(1)),error='webgl_check_failed')
            match=re.search(r'(0x[0-9a-f]+) "J210-ok-(\d+).*810x630',tree)
            if not match:
                continue
            counts.append(int(match.group(2)))
            # Exclude chrome and the changing title from the sample.
            pixels=sp.check_output(['xwd','-id',match.group(1),'-silent'],env=env,timeout=3)[-810*630*4:]
            if len(pixels)!=810*630*4:
                break
            samples.add(hashlib.sha256(pixels[4*810*210:4*810*365]).digest())
            if len(counts)>=6:
                break
        return dict(agx_open=driver,verified=max(counts,default=0),
                    changing=len(samples),samples=len(counts),display='Xvfb')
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
    if sys.argv[1:] not in (['cpu'],['agx'],['agx','--compose'],['cpu','--compose']):
        raise SystemExit(2)
    print(json.dumps(run(sys.argv[1],len(sys.argv)==3)))
