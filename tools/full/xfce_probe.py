"""Temporary, authenticated nested X server. Never replace the login WM."""
import ctypes as c
import json
import os
from pathlib import Path
import re
import secrets
import subprocess as sp
import sys
import tempfile
import time
from workspace import launch,child,renderer,uses_agx


def sample_window(window):
    # Read exactly the owned window's interior, without traversing client windows.
    x=c.CDLL('libX11.so.6')
    x.XOpenDisplay.restype=c.c_void_p
    x.XGetImage.restype=c.c_void_p
    x.XGetPixel.restype=c.c_ulong
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d:
        raise RuntimeError('display')
    samples=set()
    try:
        for _ in range(6):
            frame=c.c_void_p(x.XGetImage(d,c.c_ulong(int(window,16)),80,90,680,500,c.c_ulong(-1),2))
            if not frame:
                raise RuntimeError('frame')
            try:
                samples.add(tuple(x.XGetPixel(frame,i,j) for i in range(0,680,8) for j in range(0,500,8)))
            finally:
                x.XDestroyImage(frame)
            time.sleep(.28)
    finally:
        x.XCloseDisplay(d)
    return len(samples)




def owns_compositor():
    x=c.CDLL('libX11.so.6')
    x.XOpenDisplay.restype=c.c_void_p
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d:
        return False
    try:
        atom=x.XInternAtom(d,b'_NET_WM_CM_S0',0)
        owner=x.XGetSelectionOwner(d,atom)
        prop=sp.check_output(['xprop','-root','_NET_SUPPORTING_WM_CHECK'],text=True)
        return owner!=0 and prop.strip().endswith(' '+hex(owner))
    finally:
        x.XCloseDisplay(d)


def clients():
    if not re.fullmatch(':[1-9][0-9]{2}',os.environ['DISPLAY']) or not os.getenv('J210_NESTED'):
        raise ValueError('private display required')
    with child(['xfwm4','--compositor=on','--vblank=glx'],stdout=sp.DEVNULL) as wm:
        for _ in range(40):
            if wm.poll() is None and owns_compositor() and uses_agx(wm):
                break
            time.sleep(.1)
        else:
            raise RuntimeError('xfwm4 compositor')
        with open('gears.log','w') as log, child(
                ['stdbuf','-oL','glxgears','-info','-geometry','540x440+60+80'],stdout=log) as app:
            time.sleep(1)
            def valid(p):
                return (p.poll() is None and uses_agx(p) and
                        'libvulkan_asahi.so' in Path(f'/proc/{p.pid}/maps').read_text())
            if not (valid(wm) and valid(app) and renderer in Path('gears.log').read_text()):
                raise RuntimeError('renderer')
            print('READY',flush=True)
            if not (sys.stdin.readline().strip()=='done' and valid(wm) and valid(app) and owns_compositor()):
                raise RuntimeError('client lost')
        from browser_probe import run
        import device
        if not device.cool():
            raise RuntimeError('temperature')
        browser=run('agx','rebind',nested=True)
        if valid(wm) and owns_compositor():
            print(json.dumps(browser),flush=True)


def panel():
    if os.environ.get('DISPLAY')!=':0':
        raise ValueError('foreground only')
    import device
    if not device.cool():
        raise RuntimeError('temperature')
    for name in ('xephyr','xv'):
        sp.run(['dpkg-deb','-x',name+'.deb','xephyr'],check=True)
    base=Path('xephyr/usr').resolve()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as folder:
        display=':'+str(100+secrets.randbelow(800))
        auth=Path(folder)/'auth'
        auth.touch(mode=0o600)
        sp.run(['xauth','-f',str(auth)],input=f'add {display} . {secrets.token_hex(16)}\n',text=True,check=True)
        title='J210-'+secrets.token_hex(8)
        env=dict(os.environ,LD_LIBRARY_PATH=str(base/'lib/aarch64-linux-gnu'))
        with child([str(base/'bin/Xephyr'),display,'-auth',str(auth),'-nolisten','tcp',
                    '-screen','840x644','-title',title,'-noreset'],env=env,stdout=sp.DEVNULL) as server:
            for _ in range(60):
                tree=sp.check_output(['xwininfo','-root','-tree']).decode(errors='replace')
                match=re.search(r'(0x[0-9a-f]+) "'+title+r'".*840x644',tree)
                if match and server.poll() is None:
                    break
                time.sleep(.1)
            else:
                raise RuntimeError('Xephyr window')
            env=dict(os.environ,DISPLAY=display,XAUTHORITY=str(auth),HOME=folder,J210_NESTED='1',
                     NO_AT_BRIDGE='1',GIO_USE_VFS='local')
            cmd=launch+['dbus-run-session','--',sys.executable,'-B',str(Path(__file__).resolve()),'clients']
            with child(cmd,env=env,cwd=folder,stdin=sp.PIPE,stdout=sp.PIPE,text=True) as proc:
                if proc.stdout.readline().strip()!='READY':
                    raise RuntimeError('session failed')
                distinct=sample_window(match.group(1))
                out,_=proc.communicate('done\n',timeout=25)
                if proc.returncode or server.poll() is not None:
                    raise RuntimeError('session lost')
                return dict(browser=json.loads(out),display='X11',compositor=True,application=True,samples=6,distinct=distinct)


if __name__=='__main__':
    if sys.argv[1:]==['clients']:
        clients()
    else:
        print(json.dumps(panel()))
