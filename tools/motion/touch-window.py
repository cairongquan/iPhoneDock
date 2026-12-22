"""Owned J210 X11 test window. No global grabs, input logging or screenshots."""
import ctypes as c
import json
import os
from pathlib import Path
import runpy
import statistics
import time

def summary(samples):
    if not samples:return {'count':0}
    return dict(count=len(samples),median_ms=round(statistics.median(samples),2),
                p95_ms=round(sorted(samples)[(len(samples)*95+99)//100-1],2))

def elapsed(stamp):
    return (time.monotonic_ns()/1e6-stamp)%(2**32)

class Mask(c.Structure):
    _fields_=[('device',c.c_int),('length',c.c_int),('bits',c.POINTER(c.c_ubyte))]

class Cookie(c.Structure):
    _fields_=[('kind',c.c_int),('serial',c.c_ulong),('sent',c.c_int),
              ('display',c.c_void_p),('extension',c.c_int),('event',c.c_int),
              ('cookie',c.c_uint),('data',c.c_void_p)]

class Touch(c.Structure):
    _fields_=Cookie._fields_[:6]+[('stamp',c.c_ulong),('device',c.c_int),
              ('source',c.c_int),('detail',c.c_int),('root',c.c_ulong),
              ('window',c.c_ulong),('child',c.c_ulong),('rx',c.c_double),
              ('ry',c.c_double),('x',c.c_double),('y',c.c_double)]

def subscribe(d,w):
    xi=c.CDLL('libXi.so.6')
    major,minor=c.c_int(2),c.c_int(2)
    if xi.XIQueryVersion(d,c.byref(major),c.byref(minor)) or (major.value,minor.value)<(2,2):
        raise RuntimeError('XI 2.2 required')
    bits=(c.c_ubyte*3)(0,0,0x1c)
    mask=Mask(1,3,bits)
    if xi.XISelectEvents(d,w,c.byref(mask),1):raise RuntimeError('touch selection')
    return xi

def main():
    if os.getenv('DISPLAY')!=':0' or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise RuntimeError('expected J210 desktop')
    automatic=os.getenv("J210_AUTO_COLOR")=="1"
    attrs=runpy.run_path(str(Path(__file__).with_name('xfwm-compare.py')))['Attributes']
    x=c.CDLL('libX11.so.6')
    comp=c.CDLL('libXcomposite.so.1')
    for name in ('XOpenDisplay','XGetImage','XCreateGC'):getattr(x,name).restype=c.c_void_p
    for name in ('XCreatePixmap','XCreateWindow','XDefaultRootWindow','XGetPixel'):getattr(x,name).restype=c.c_ulong
    comp.XCompositeGetOverlayWindow.restype=c.c_ulong
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d.value:raise RuntimeError('X11')
    root=c.c_ulong(x.XDefaultRootWindow(d))
    a=attrs(background_pixel=0x17364a,override_redirect=1)
    w=c.c_ulong(x.XCreateWindow(d,root,504,468,1040,600,0,24,1,None,c.c_ulong(514),c.byref(a)))
    overlay=c.c_ulong(comp.XCompositeGetOverlayWindow(d,root))
    gc=c.c_void_p(x.XCreateGC(d,w,0,None))
    buf=c.c_ulong(x.XCreatePixmap(d,w,1040,600,24))
    x.XSetGraphicsExposures(d,gc,0)
    def rect(color,left,top,width,height):
        x.XSetForeground(d,gc,c.c_ulong(color))
        x.XFillRectangle(d,buf,gc,left,top,width,height)
    def stripe(left):
        rect(0x153044,0,420,1040,180)
        for i in range(0,240,40):rect(0x89e8ce,left+i,420,20,180)
        x.XCopyArea(d,buf,w,gc,0,420,1040,180,0,420)
    event=(c.c_long*24)()
    times=[];dispatch=[];miss=bad=drags=0
    try:
        if not automatic:xi=subscribe(d,w)
        x.XMapRaised(d,w)
        stripe(400)
        x.XSync(d,0)
        print('READY',flush=True)
        until=time.monotonic()+105
        n=0
        pending=None;last=0
        if automatic:time.sleep(.5)
        while time.monotonic()<until:
            if pending is not None and time.monotonic()-last>=1/60:
                stripe(pending);x.XFlush(d);pending=None;last=time.monotonic()
            if automatic:
                if n==10:break
                time.sleep(.45)
                stamp=None
            else:
                if not x.XPending(d):
                    time.sleep(.001);continue
                x.XNextEvent(d,c.byref(event))
                cookie=Cookie.from_buffer(event)
                if cookie.kind!=35 or not x.XGetEventData(d,c.byref(cookie)):continue
                try:
                    if cookie.event not in (18,19):continue
                    e=Touch.from_address(cookie.data)
                    if e.window!=w.value:continue
                    if e.y>=420:
                        pending=max(0,min(800,int(e.x)-120))
                        drags+=1;continue
                    if cookie.event!=18 or n>=10:continue
                    stamp=e.stamp&0xffffffff
                finally:x.XFreeEventData(d,c.byref(cookie))
            start=time.monotonic()
            delay=elapsed(stamp) if stamp is not None else None
            color=(0x126a72,0x31548b)[n%2]
            rect(color,0,0,1040,420)
            n+=1
            for i in range(min(n,10)):rect(0xf4df98,100+i*86,330,64,14)
            x.XCopyArea(d,buf,w,gc,0,0,1040,420,0,0)
            x.XFlush(d)
            while True:
                im=c.c_void_p(x.XGetImage(d,overlay,1024,650,1,1,c.c_ulong(0xffffff),2))
                if not im.value:raise RuntimeError('readback')
                v=x.XGetPixel(im,0,0)&0xffffff
                x.XDestroyImage(im)
                if time.monotonic()-start>.25:miss+=1;break
                if v==color:
                    dispatch.append((time.monotonic()-start)*1000)
                    if delay is None:break
                    if delay<500:times.append(elapsed(stamp))
                    else:bad+=1
                    break
                time.sleep(.001)
            if n==10:until=min(until,time.monotonic()+2)
        print(json.dumps(dict(automatic=automatic,updates=n,motion_events=drags,x_event_to_pixel=summary(times),
                              handler_to_pixel=summary(dispatch),missed=miss,clock_rejected=bad)),flush=True)
    finally:
        x.XFreePixmap(d,buf);x.XFreeGC(d,gc);x.XDestroyWindow(d,w);comp.XCompositeReleaseOverlayWindow(d,root);x.XCloseDisplay(d)

if __name__=='__main__':main()
