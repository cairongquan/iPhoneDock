"""Single-process staging experiment on private Xvfb only. No desktop pixels."""
import ctypes as c
import json
import os
from pathlib import Path
import re
import sys
import time
from scene import _bind

I,U,P,S,F=c.c_int,c.c_ulong,c.c_void_p,c.c_char_p,c.c_float
W,H=320,192


class Image(c.Structure):
    _fields_=[(name,I) for name in ('width','height','xoffset','format')]+[('data',P)]+[
        (name,I) for name in ('order','unit','bit_order','pad','depth','stride','bits')]+[
        (name,U) for name in ('red','green','blue')]


def run(backend):
    if (os.getenv('J210_VIRTUAL')!='1' or not re.fullmatch(r':[1-9][0-9]+',os.getenv('DISPLAY',''))
            or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0')):
        raise ValueError('requires private J210 display')
    if backend=='cpu':
        for key in ("MESA_LOADER_DRIVER_OVERRIDE","GALLIUM_DRIVER","LD_LIBRARY_PATH"):
            os.environ.pop(key,None)
        os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
    elif backend!='agx':
        raise ValueError('backend')
    x=c.CDLL('libX11.so.6')
    gl=c.CDLL('libGL.so.1')
    d=_bind(x,'XOpenDisplay',P,S)(None)
    if not d:
        raise RuntimeError('display')
    def X(name,ret,*types):
        fn=_bind(x,'X'+name,ret,P,*types)
        return lambda *args: fn(d,*args)
    def G(name,ret,*types):
        return _bind(gl,'gl'+name,ret,*types)
    root=X('DefaultRootWindow',U)()
    ext=I()
    if X('QueryExtension',I,S,P,P,P)(b'DRI3',c.byref(ext),c.byref(ext),c.byref(ext)):
        raise RuntimeError('expected no DRI3')
    if X('DefaultDepth',I,I)(0)!=24:
        raise RuntimeError('depth')
    win=X('CreateSimpleWindow',U,U,I,I,I,I,I,U,U)(root,0,0,W,H,0,0,0)
    X('MapWindow',I,U)(win)
    visual=G('XChooseVisual',P,P,I,P)(d,0,(I*3)(4,5,0))
    if not visual:
        raise RuntimeError('no double-buffered RGBA visual')
    ctx=G('XCreateContext',P,P,P,P,I)(d,visual,None,1)
    if not ctx or not G('XMakeCurrent',I,P,U,P)(d,win,ctx):
        raise RuntimeError('context')
    renderer=G('GetString',S,I)(0x1f01).decode()
    if backend=='agx':
        if not ('zink' in renderer and 'Apple A12' in renderer and any(
                fd.resolve()==Path('/dev/dri/renderD128') for fd in Path('/proc/self/fd').glob('*'))):
            raise RuntimeError('AGX unconfirmed')
    elif 'llvmpipe' not in renderer:
        raise RuntimeError('software unconfirmed')
    pix=X('CreatePixmap',U,U,I,I,I)(root,W,H,24)
    gc=X('CreateGC',P,U,U,P)(pix,0,None)
    grab=X('GetImage',P,U,I,I,I,I,U,I)
    destroy=_bind(x,'XDestroyImage',I,P)
    pixel=_bind(x,'XGetPixel',U,P,I,I)
    tex=I()
    G('GenTextures',None,I,P)(1,c.byref(tex))
    G('BindTexture',None,I,I)(0xde1,tex.value)
    for key in (0x2800,0x2801):
        G('TexParameteri',None,I,I,I)(0xde1,key,0x2600)
    G('BlendFunc',None,I,I)(0x302,0x303)  # SRC_ALPHA, ONE_MINUS_SRC_ALPHA
    for n in range(120):
        colors=[((17*n)%256)<<16|0x40a0,0x408000|(31*n)%256]
        for row,color in enumerate(colors):
            X('SetForeground',I,P,U)(gc,color)
            X('FillRectangle',I,U,P,I,I,I,I)(pix,gc,0,row*H//2,W,H//2)
        src=grab(pix,0,0,W,H,0xffffff,2)
        if not src:
            raise RuntimeError('pixmap')
        img=c.cast(src,c.POINTER(Image)).contents
        if (img.bits,img.stride,img.order,img.depth)!=(32,4*W,0,24) or not img.data:
            raise RuntimeError((img.bits,img.stride,img.order,img.red,img.green,img.blue))
        # BGRX to RGB, discard undefined padding alpha.
        G('TexImage2D',None,*([I]*8),P)(0xde1,0,0x1907,W,H,0,0x80e1,0x1401,img.data)
        destroy(src)
        G('Enable',None,I)(0xde1)
        G('Color4f',None,F,F,F,F)(1,1,1,1)
        G('Begin',None,I)(7)
        for a,b in ((0,0),(1,0),(1,1),(0,1)):
            G('TexCoord2f',None,F,F)(a,b)
            G('Vertex2f',None,F,F)(2*a-1,1-2*b)
        G('End',None)()
        # Cover the right half with a translucent blue quad.
        G('Disable',None,I)(0xde1)
        G('Enable',None,I)(0xbe2)
        G('Color4f',None,F,F,F,F)(0,0,1,.5)
        G('Rectf',None,F,F,F,F)(0,-1,1,1)
        G('Disable',None,I)(0xbe2)
        if G('GetError',I)():
            raise RuntimeError('GL draw')
        G('XSwapBuffers',None,P,U)(d,win)
        G('Finish',None)()
        # GL completion need not include X presentation.
        deadline=time.monotonic()+.25
        while True:
            out=grab(win,0,0,W,H,0xffffff,2)
            if not out:
                raise RuntimeError('output capture')
            observed=[pixel(out,xpos,y) for xpos in (W//4,3*W//4) for y in (H//4,3*H//4)]
            destroy(out)
            if observed[:2]==colors and all(
                    abs(2*((mixed>>shift)&255)-((base>>shift)&255)-(255 if shift==0 else 0))<=3
                    for mixed,base in zip(observed[2:],colors) for shift in (0,8,16)):
                break
            if time.monotonic()>=deadline:
                raise RuntimeError(f'window mismatch at frame {n}: {observed} vs {colors}')
            time.sleep(.002)
    X('CloseDisplay',I)()
    return dict(renderer=renderer,verified=120,width=W,height=H,transfer='XGetImage')


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1])))
