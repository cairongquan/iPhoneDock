"""Foreground J210 X11 only. Compare four owned window colors with the overlay.
Return match counts only. A match does not identify the rendering backend.
"""
import ctypes as c
import json
import os
from pathlib import Path
import subprocess
import time
from xfce_probe import owns_compositor


def foreground():
    def login(*args):
        return subprocess.check_output(['loginctl',*args],text=True,timeout=1).strip()
    session=login('show-seat','seat0','-p','ActiveSession','--value')
    if not session:
        return False
    props=login('show-session',session,'-p','Type','-p','Class','-p','Display','-p','Active','-p','LockedHint')
    return {'Display=:0','Active=yes','Type=x11','LockedHint=no','Class=user'}<=set(props.splitlines())


def sample(x, display, window, col, row, expected):
    image=c.c_void_p(x.XGetImage(display,window,col,row,1,1,c.c_ulong(-1),2))
    if not image.value:
        return False
    try:
        return (x.XGetPixel(image,0,0) & 0xffffff)==expected
    finally:
        x.XDestroyImage(image)


def probe():
    if os.environ.get('DISPLAY')!=':0' or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        return {'error':'wrong-target'}
    if not foreground():
        return {'error':'not-foreground'}
    if not owns_compositor():
        return {'error':'no-owner'}
    return compare_colors()


def compare_colors():
    x=c.CDLL('libX11.so.6')
    composite=c.CDLL('libXcomposite.so.1')
    x.XOpenDisplay.restype=x.XGetImage.restype=c.c_void_p
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d.value:
        return {'error':'no-display'}
    root=x.XDefaultRootWindow(d)
    overlay=composite.XCompositeGetOverlayWindow(d,root)
    w=x.XCreateSimpleWindow(d,root,40,40,192,152,0,0,0)
    matches=0
    try:
        x.XStoreName(d,w,b'J210 display check')
        x.XMapRaised(d,w)
        x.XSync(d,0)
        time.sleep(.6)
        px,py,child=c.c_int(),c.c_int(),c.c_ulong()
        for color in (0x21718e,0x784d34,0x305831,0x3364ad):
            x.XSetWindowBackground(d,w,color)
            x.XClearWindow(d,w)
            x.XSync(d,0)
            time.sleep(.35)
            if not foreground():
                return {'error':'lost-foreground'}
            if not owns_compositor():
                return {'error':'lost-owner'}
            if not x.XTranslateCoordinates(d,w,root,96,76,c.byref(px),c.byref(py),c.byref(child)):
                return {'error':'window-moved'}
            if sample(x,d,w,96,76,color) and sample(x,d,overlay,px.value,py.value,color):
                matches+=1
        return {'matched':matches,'samples':4}
    finally:
        x.XDestroyWindow(d,w)
        composite.XCompositeReleaseOverlayWindow(d,root)
        x.XCloseDisplay(d)


if __name__=='__main__':
    print(json.dumps(probe()))
