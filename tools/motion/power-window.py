"""Compare a fixed-rate owned X11 workload on battery. No brightness changes."""
import ctypes as c
import os
from pathlib import Path
import runpy
import json
import time

def main():
    if os.getenv('DISPLAY')!=':0' or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise RuntimeError('expected J210 desktop')
    attrs=runpy.run_path(str(Path(__file__).with_name('xfwm-compare.py')))['Attributes']
    x=c.CDLL('libX11.so.6')
    x.XOpenDisplay.restype=c.c_void_p
    x.XDefaultRootWindow.restype=x.XCreateWindow.restype=c.c_ulong
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d.value:raise RuntimeError('X11')
    root=c.c_ulong(x.XDefaultRootWindow(d))
    a=attrs(background_pixel=0x20506a,override_redirect=1)
    w=c.c_ulong(x.XCreateWindow(d,root,510,510,600,400,0,24,1,None,c.c_ulong(514),c.byref(a)))
    batt=Path('/sys/class/power_supply/macsmc-battery')
    bright=next(Path('/sys/class/backlight').glob('*/actual_brightness'))
    points=[]
    try:
        x.XMapRaised(d,w)
        start=time.monotonic()
        for i in range(600):
            time.sleep(max(0,start+i/30-time.monotonic()))
            x.XMoveWindow(d,w,510+8*abs(i%100-50),510)
            x.XSync(d,0)
            if i%30==0:
                temps=[int(Path(f'/sys/class/thermal/thermal_zone{n}/temp').read_text()) for n in range(3)]
                if not all(0<t<limit for t,limit in zip(temps,(38000,65000,65000))):raise RuntimeError('temperature')
                if (batt/'status').read_text().strip()!='Discharging':raise RuntimeError('battery required')
                points.append([int((batt/'power_now').read_text()),int(bright.read_text()),*temps])
        print(json.dumps(dict(seconds=round(time.monotonic()-start,3),samples=points)),flush=True)
    finally:
        x.XDestroyWindow(d,w);x.XCloseDisplay(d)

if __name__=='__main__':main()
