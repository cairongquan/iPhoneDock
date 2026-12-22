"""Local Weston + Xwayland session. Probe only the test compositor window."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess as sp
import sys
import tempfile
import time

gpu = Path.home()/'.local/share/j210-gpu/gpu-session.py'
renderer = 'zink Vulkan 1.3(Apple A12 (G11P 11)'
launch = [sys.executable,'-B',str(gpu),'run']


def nested_display(log, outer):
    match = re.search(r'xserver listening on display (:[0-9]+)\s*$', log, re.M)
    if not match or 'GL renderer: '+renderer not in log:
        return None
    name = match.group(1)
    if name in (outer.split('.')[0],':0'):
        raise ValueError('unexpected display')
    return name


@contextmanager
def child(command, **kwargs):
    p=sp.Popen(command,stderr=sp.DEVNULL,**kwargs)
    try:
        yield p
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=4)
            except sp.TimeoutExpired:
                p.kill()
                p.wait()


def uses_agx(p):
    return any(fd.resolve()==Path('/dev/dri/renderD128')
               for fd in Path('/proc',str(p.pid),'fd').glob('*'))


def motion(window):
    frames=set()
    for _ in range(6):
        data=sp.check_output(['xwd','-silent','-id',window],timeout=3)
        # Fixed 840x644 test window at depth 24, ignore decorations.
        pixels=data[-840*644*4:]
        if len(pixels)!=840*644*4:
            raise ValueError('short frame')
        crop=b''.join(pixels[4*(y*840+80):4*(y*840+760)] for y in range(90,590))
        frames.add(hashlib.sha256(crop).digest())
        time.sleep(.28)
    return len(frames)


def test_windows():
    tree=sp.check_output(['xwininfo','-root','-tree'],timeout=3).decode(errors='replace')
    return set(re.findall(r'(0x[0-9a-f]+) "Weston Compositor - screen0".*840x644',tree))


def probe_client(weston,env,folder,prior,panel):
    # Exclude windows present before this invocation. Never capture the root.
    for _ in range(30):
        windows=test_windows()-prior
        if windows:
            break
        time.sleep(.1)
    if len(windows)!=1:
        raise ValueError('no unique test surface')
    window=windows.pop()
    with (folder/'renderer').open('w+') as output, child(
            launch+['stdbuf','-oL','glxgears','-info','-geometry','540x440+40+70'],
            env=env,stdout=output) as app:
        for _ in range(60):
            if app.poll() is not None or weston.poll() is not None:
                raise RuntimeError('renderer exited')
            if 'GL_RENDERER   = '+renderer in (folder/'renderer').read_text():
                break
            time.sleep(.1)
        else:
            raise RuntimeError('renderer identity')
        time.sleep(.6)
        if window not in test_windows() or weston.poll() is not None:
            raise RuntimeError('test window closed')
        distinct=motion(window)
        if window not in test_windows() or weston.poll() is not None or app.poll() is not None:
            raise RuntimeError('test stopped')
        return dict(compositor=uses_agx(weston),application=uses_agx(app),
                    distinct=distinct,samples=6,display='X11' if panel else 'Xvfb')


def session(probe=False,panel=False):
    if hashlib.sha256(gpu.read_bytes()).hexdigest()!='4ae94e73888f976877a40d86a2bd073485cf925763bc503f4e832e25d62e8555':
        raise ValueError('unexpected launcher')
    if panel and (not probe or os.environ.get('DISPLAY')!=':0' or os.getenv('J210_VIRTUAL')):
        raise ValueError('requires foreground X11')
    if probe and not panel and (not os.environ.get('J210_VIRTUAL') or os.environ['DISPLAY']==':0'):
        raise ValueError('requires isolated display')
    runtime=Path(os.environ['XDG_RUNTIME_DIR'])
    with tempfile.TemporaryDirectory(dir=runtime,prefix='j210-') as tmp:
        folder=Path(tmp)
        log=folder/'weston.log'
        config=folder/'weston.ini'
        config.write_text('[core]\nrepaint-window=16\n[shell]\nanimation=zoom\nclose-animation=fade\n'
                          '[launcher]\nicon=/usr/share/icons/hicolor/48x48/apps/org.xfce.appfinder.png\n'
                          'path=/usr/bin/python3 -B '+str(gpu)+' apps\n')
        sock=folder.name+'-wl'
        width,height=(840,644) if probe else (1120,860)
        cmd=launch+['weston','--xwayland','--backend=x11-backend.so','--renderer=gl',
                    '--config='+str(config),'--socket='+sock,'--log='+str(log),
                    '--width='+str(width),'--height='+str(height),'--idle-time=0']
        prior=test_windows() if probe else set()
        with child(cmd,stdout=sp.DEVNULL) as weston:
            for _ in range(100):
                if weston.poll() is not None:
                    raise RuntimeError('Weston exited')
                display=nested_display(log.read_text() if log.exists() else '',os.environ['DISPLAY'])
                if display and (runtime/sock).is_socket():
                    break
                time.sleep(.1)
            else:
                raise RuntimeError('Xwayland startup')
            env=dict(os.environ,DISPLAY=display)
            env.pop('WAYLAND_DISPLAY',None)
            if probe:
                return probe_client(weston,env,folder,prior,panel)
            with child(launch+['xfce4-terminal','--disable-server','--title=A12 GPU'],env=env):
                return weston.wait()


if __name__=='__main__':
    def stop(*_):
        raise SystemExit(143)
    signal.signal(signal.SIGTERM,stop)
    if sys.argv[1:]==['--probe']:
        print(json.dumps(session(True)))
    elif sys.argv[1:]==['--panel']:
        print(json.dumps(session(True,True)))
    elif not sys.argv[1:]:
        sys.exit(session())
    else:
        raise SystemExit(2)
