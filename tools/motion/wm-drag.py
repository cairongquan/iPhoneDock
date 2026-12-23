"""J210 XFWM titlebar drag. Only report aggregate positions of our marker."""
import ctypes as c
import json
import os
from pathlib import Path
from statistics import median
import time

I,U,P=c.c_int,c.c_ulong,c.c_void_p

class Image(c.Structure):
    _fields_=[('dimensions',I*4),('data',P),('format',I*6),('bits',I)]

def main():
    if os.getenv('DISPLAY')!=':0' or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise RuntimeError('J210 only')
    for i,limit in enumerate((38000,65000,65000)):
        if not 0<int(Path(f'/sys/class/thermal/thermal_zone{i}/temp').read_text())<limit:
            raise RuntimeError('temperature')
    x=c.CDLL('libX11.so.6')
    xt=c.CDLL('libXtst.so.6')
    comp=c.CDLL('libXcomposite.so.1')
    x.XOpenDisplay.restype=x.XGetImage.restype=P
    for fn in ('XDefaultRootWindow','XCreateSimpleWindow','XInternAtom','XGetSelectionOwner'):
        getattr(x,fn).restype=U
    comp.XCompositeGetOverlayWindow.restype=U
    d=P(x.XOpenDisplay(None))
    if not d.value:raise RuntimeError('no X11')
    root=U(x.XDefaultRootWindow(d))
    def pointer():
        r,child,rx,ry,lx,ly,mask=U(),U(),I(),I(),I(),I(),I()
        if not x.XQueryPointer(d,root,*map(c.byref,(r,child,rx,ry,lx,ly,mask))):raise RuntimeError('pointer')
        return rx.value,ry.value,child.value,mask.value
    def move(a,b):
        xt.XTestFakeMotionEvent(d,-1,a,b,U(0));x.XFlush(d)
    def button(state):
        xt.XTestFakeButtonEvent(d,1,state,U(0));x.XFlush(d)
    def position():
        a,b,child=I(),I(),U()
        x.XTranslateCoordinates(d,w,root,0,0,c.byref(a),c.byref(b),c.byref(child))
        return a.value,b.value
    def marker():
        im=P(x.XGetImage(d,surface,0,row,2048,1,U(0xffffff),2))
        if not im.value:raise RuntimeError('readback')
        try:
            h=Image.from_address(im.value)
            if h.bits!=32:raise RuntimeError('pixel format')
            idx=c.string_at(h.data,8192).find(bytes.fromhex('6137ad')+b'\0')
            return idx//4 if idx>=0 else None
        finally:x.XDestroyImage(im)
    original=pointer()
    if original[3]:raise RuntimeError('pointer busy')
    w=U(x.XCreateSimpleWindow(d,root,340,420,900,620,0,0,0xad3761))
    x.XStoreName(d,w,b'J210  |  Window drag test')
    x.XMapRaised(d,w);x.XSync(d,0);time.sleep(.7)
    cm=x.XGetSelectionOwner(d,U(x.XInternAtom(d,b'_NET_WM_CM_S0',0)))
    surface=U(comp.XCompositeGetOverlayWindow(d,root)) if cm else root
    held=False
    try:
        x.XMoveWindow(d,w,340,420);x.XSync(d,0);time.sleep(.45)
        start,top=position();row=top+300
        if not 80<start<600 or not 100<top<800:raise RuntimeError('geometry')
        a,b=start+300,top-14
        move(a,b);time.sleep(.1)
        # Only press if the pointer is on this window's own WM frame.
        r,parent,children,count=U(),U(),P(),I()
        x.XQueryTree(d,w,c.byref(r),c.byref(parent),c.byref(children),c.byref(count))
        if children.value:x.XFree(children)
        if parent.value==root.value or pointer()!=(a,b,parent.value,0):raise RuntimeError('frame')
        ref=marker()
        if ref is None or abs(ref-start)>2:raise RuntimeError('marker mismatch')
        button(1);held=True;time.sleep(.08)
        for off in range(5,36,5):move(a+off,b);time.sleep(.04)
        time.sleep(.2)
        print('delta',position()[0]-start, 'pointer',pointer()[0]-a,flush=True)
        if abs(position()[0]-start-35)>18:raise RuntimeError('drag not active')
        errors=[];positions=[];miss=0
        t0=time.monotonic();last=-1
        while True:
            t=time.monotonic()-t0
            if t>=4:break
            i=int(t*60)
            if i==last:time.sleep(.001);continue
            last=i
            dx=35+8*(60-abs(i%120-60))
            move(a+dx,b)
            visible=marker()
            if visible is None:miss+=1;continue
            errors.append(abs(visible-start-dx))
            positions.append(visible)
        time.sleep(.15)
        end=marker()
        if not errors:raise RuntimeError('no samples')
        print(json.dumps(dict(composited=bool(cm),samples=len(errors),missing=miss,
                  distinct_steps=sum(p!=q for p,q in zip(positions,positions[1:])),
                  median_lag_px=median(errors),p95_lag_px=sorted(errors)[int(.95*len(errors))],
                  end_error_px=None if end is None else abs(end-start-dx))),flush=True)
    finally:
        if held:button(0)
        x.XDestroyWindow(d,w)
        if cm:comp.XCompositeReleaseOverlayWindow(d,root)
        move(*original[:2]);x.XSync(d,0);x.XCloseDisplay(d)

if __name__=='__main__':main()
