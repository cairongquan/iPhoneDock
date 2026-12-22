"""Compare owned test windows on private Xvfb. Never replace the login WM."""
import ctypes as c
import json
import os
from pathlib import Path
import re
import statistics
import subprocess as sp
import tempfile
import time


class Attributes(c.Structure):
    _fields_=[('background_pixmap',c.c_ulong),('background_pixel',c.c_ulong),
              ('border_pixmap',c.c_ulong),('border_pixel',c.c_ulong),
              ('bit_gravity',c.c_int),('win_gravity',c.c_int),('backing_store',c.c_int),
              ('backing_planes',c.c_ulong),('backing_pixel',c.c_ulong),('save_under',c.c_int),
              ('event_mask',c.c_long),('do_not_propagate_mask',c.c_long),
              ('override_redirect',c.c_int),('colormap',c.c_ulong),('cursor',c.c_ulong)]


def compare(adapter):
    if os.getenv('J210_VIRTUAL')!='1' or not re.fullmatch(r':[1-9]\d{1,2}',os.getenv('DISPLAY','')):
        raise RuntimeError('private Xvfb required')
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise RuntimeError('J210 required')
    for i,limit in enumerate((38000,65000,65000)):
        if not 0<int(Path(f'/sys/class/thermal/thermal_zone{i}/temp').read_text())<limit:
            raise RuntimeError('temperature')
    library=Path(adapter).resolve()
    if not library.is_file():raise RuntimeError('missing adapter')
    with tempfile.TemporaryDirectory() as folder:
        config=Path(folder)/'xfce4/xfconf/xfce-perchannel-xml'
        config.mkdir(parents=True)
        (config/'xfwm4.xml').write_text('<channel name="xfwm4" version="1.0"><property name="general" type="empty"><property name="vblank_mode" type="string" value="glx"/><property name="use_compositing" type="bool" value="true"/></property></channel>')
        env=dict(os.environ,XDG_CONFIG_HOME=folder,XDG_CACHE_HOME=folder)
        gpu=Path.home()/'.local/share/j210-gpu/gpu-session.py'
        cmd=['dbus-run-session','--','python3','-B',str(gpu),'run','env',
             'LD_PRELOAD='+str(library),'xfwm4','--sm-client-disable','--compositor=on','--vblank=glx']
        with open(Path(folder)/'wm.log','w+') as log:
            proc=sp.Popen(cmd,env=env,stdout=log,stderr=log,start_new_session=True)
            try:
                time.sleep(1.5)
                if proc.poll() is not None:raise RuntimeError('WM stopped')
                maps=[]
                for p in Path('/proc').iterdir():
                    if p.name.isdigit():
                        try:
                            if (p/'comm').read_text().strip()=='xfwm4' and str(library) in (p/'maps').read_text():maps.append(p)
                        except (OSError,PermissionError):pass
                if len(maps)!=1 or 'libvulkan_asahi' not in (maps[0]/'maps').read_text():
                    raise RuntimeError('owned A12 WM not confirmed')
                result=scene()
                log.flush();log.seek(0);data=log.read()
                result.update(adapter=library.name,damage_uploads=data.count('DAMAGE_UPLOAD'))
                if 'DAMAGE_UPLOAD' not in data and 'J210 GL upload' not in data:
                    raise RuntimeError('adapter did not upload; result is invalid')
                print(json.dumps(result),flush=True)
                print(data,flush=True)
            finally:
                import signal
                if proc.poll() is None:os.killpg(proc.pid,signal.SIGTERM)
                try:proc.wait(3)
                except sp.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL);proc.wait()


def scene():
    x=c.CDLL('libX11.so.6');comp=c.CDLL('libXcomposite.so.1')
    x.XOpenDisplay.restype=c.c_void_p
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d.value:raise RuntimeError('display')
    x.XDefaultRootWindow.restype=c.c_ulong
    root=x.XDefaultRootWindow(d)
    x.XCreateWindow.restype=c.c_ulong
    attrs=Attributes(background_pixel=0x21718e,override_redirect=1)
    w=x.XCreateWindow(d,c.c_ulong(root),80,300,420,260,0,24,1,None,
                      c.c_ulong((1<<1)|(1<<9)),c.byref(attrs))
    comp.XCompositeGetOverlayWindow.restype=c.c_ulong
    overlay=comp.XCompositeGetOverlayWindow(d,c.c_ulong(root))
    x.XGetImage.restype=c.c_void_p
    x.XGetPixel.restype=c.c_ulong
    values=[];misses=0
    try:
        x.XMapRaised(d,c.c_ulong(w));x.XSync(d,0);time.sleep(.5)
        for i in range(36):
            px=80+(i if i<18 else 35-i)*16
            color=(0x21718e,0x784d34)[i%2]
            start=time.perf_counter()
            x.XMoveWindow(d,c.c_ulong(w),px,300)
            x.XSetWindowBackground(d,c.c_ulong(w),c.c_ulong(color));x.XClearWindow(d,c.c_ulong(w));x.XFlush(d)
            while True:
                im=c.c_void_p(x.XGetImage(d,c.c_ulong(overlay),px+210,430,1,1,c.c_ulong(0xffffff),2))
                if not im.value:raise RuntimeError('sample')
                value=x.XGetPixel(im,0,0)&0xffffff;x.XDestroyImage(im)
                elapsed=1000*(time.perf_counter()-start)
                if value==color:
                    values.append(elapsed);break
                if elapsed>200:
                    misses+=1;break
                time.sleep(.002)
        return dict(matched=len(values),missed=misses,median_ms=round(statistics.median(values),3) if values else None,
                    p95_ms=round(sorted(values)[int(.95*(len(values)-1))],3) if values else None)
    finally:
        x.XDestroyWindow(d,c.c_ulong(w));comp.XCompositeReleaseOverlayWindow(d,c.c_ulong(root));x.XCloseDisplay(d)


if __name__=='__main__':
    import sys
    compare(sys.argv[1])
