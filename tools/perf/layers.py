"""J210 single-process GPU compositor experiment. No modeset, flip or screen capture."""
from contextlib import contextmanager
import ctypes as c
import fcntl
import json
import math
import os
from pathlib import Path
import statistics
import struct
import time

from scene import _attrs, _bind, _display
from linear import Target

W,H=1536,2048
P,I,F,S=c.c_void_p,c.c_int,c.c_float,c.c_char_p
BG=(18,36,58)
BASE=(46,158,186)
TOP=(246,122,70)


def geometry(n):
    # Sweep a cached window, then ease it back while shrinking and fading.
    t=(n%120)/60
    progress=t if t<1 else 1-(t-1)**2*(3-2*(t-1))
    scale=1 if t<=1 else 1-.35*math.sin(math.pi*(t-1))**2
    return round(120+850*progress),850,round(420*scale),round(260*scale),scale*.75


def damage(old,new):
    if old is None:
        return 0,0,W,H
    left=min(old[0],new[0])
    top=min(old[1],new[1])
    right=max(old[0]+old[2],new[0]+new[2])
    bottom=max(old[1]+old[3],new[1]+new[3])
    return left,top,right-left,bottom-top


def summary(samples):
    ordered=sorted(samples)
    return dict(frames=len(samples),median_ms=round(statistics.median(samples),2),
                p95_ms=round(ordered[math.ceil(len(samples)*.95)-1],2),
                over_budget=sum(t>1000/60 for t in samples))


def cool():
    for n,limit in enumerate((38000,65000,65000)):
        if not 0<int(Path(f'/sys/class/thermal/thermal_zone{n}/temp').read_text())<limit:
            raise RuntimeError('thermal gate')


@contextmanager
def framebuffer(target):
    # Register only our own buffer on the display node. No CRTC calls.
    drm=c.CDLL('libdrm.so.2',use_errno=True)
    fd=os.open('/dev/dri/card0',os.O_RDWR)
    handle,fb=c.c_uint(),c.c_uint()
    vec=c.c_uint*4
    try:
        if drm.drmPrimeFDToHandle(fd,target.fd,c.byref(handle)):
            raise OSError(c.get_errno(),'DRM PRIME import')
        if drm.drmModeAddFB2(fd,W,H,target.format,vec(handle.value),vec(target.stride),vec(),c.byref(fb),0):
            raise OSError(c.get_errno(),'register XR24')
        try:
            yield
        finally:
            if drm.drmModeRmFB(fd,fb):
                raise OSError(c.get_errno(),'release XR24')
    finally:
        os.close(fd)


def check(target,rect,pixmap,area,top):
    x,y,w,h,alpha=rect
    blend=tuple(round(a*alpha+b*(1-alpha)) for a,b in zip(top,BASE))
    # Explicitly synchronize only validation samples. XR24 is BGRX in memory.
    fcntl.ioctl(target.fd,0x40086200,struct.pack('Q',1))
    try:
        if pixmap:
            t=time.perf_counter()
            pixmap.publish(area)
            copy_ms=1000*(time.perf_counter()-t)
        for u,v,color in [(10,10,BG),(90,810,BASE),(x+5,y+5,blend),
                          (x+w-5,y+h-5,blend),(x+w+5,y+5,BASE),(x-5,y+5,BASE)]:
            k=v*target.stride+4*u
            rgb=target.mapping[k:k+3][::-1]
            if pixmap and (pixmap.pixel(u,v)!=rgb or pixmap.pixel(u,v,True)!=rgb):
                raise ValueError("X11 pixmap mismatch")
            if len(rgb)!=3 or any(abs(a-b)>2 for a,b in zip(rgb,color)):
                raise ValueError((u,v,list(rgb),color))
    finally:
        fcntl.ioctl(target.fd,0x40086200,struct.pack('Q',5))
    return copy_ms if pixmap else 0.


def run(shared=False,full=False,eager=False,clip=False):
    if (b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0')
        or Path('/sys/class/drm/card0/device/driver').resolve().name!='simple-framebuffer'
        or os.getenv('GALLIUM_DRIVER')!='zink'):
        raise RuntimeError('expected J210 simpledrm and GPU session')
    cool()
    egl=c.CDLL('libEGL.so.1')
    gl=c.CDLL('libGLESv2.so.2')
    d,fd,node,dev=_display(egl,False)
    if node!='renderD128' or not _bind(egl,'eglInitialize',I,P,P,P)(d,None,None):
        raise RuntimeError('EGL device')
    cfg,count=P(),I()
    attrs=_attrs(0x3033,0,0x3040,4,0x3024,8,0x3023,8,0x3022,8)
    if not _bind(egl,'eglChooseConfig',I,P,P,P,I,P)(d,attrs,c.byref(cfg),1,c.byref(count)) or not count.value:
        raise RuntimeError('EGL config')
    ctx=_bind(egl,'eglCreateContext',P,P,P,P,P)(d,cfg,None,_attrs(0x3098,2))
    if not ctx or not _bind(egl,'eglMakeCurrent',I,P,P,P,P)(d,None,None,ctx):
        raise RuntimeError('EGL context')
    def g(name,*args,ret=None):
        types=[I if isinstance(a,int) else F if isinstance(a,float) else S if isinstance(a,bytes) else P for a in args]
        return _bind(gl,'gl'+name,ret,*types)(*args)
    renderer=g('GetString',0x1f01,ret=S).decode()
    if 'Apple A12' not in renderer or 'zink' not in renderer:
        raise RuntimeError('renderer')
    tex=(I*4)()
    g('GenTextures',4,tex)
    g('BindTexture',0xde1,tex[0])
    target=Target(egl,d,dev,W,H,scanout=True)
    try:
        with framebuffer(target):
            pixmap=None
            if shared:
                from shared_pixmap import Pixmap
                pixmap=Pixmap(target)
            try:
                result=draw(g,tex,target,pixmap,full,eager,clip)
            finally:
                if pixmap:
                    pixmap.close()
            return dict(result,renderer=renderer,stride=target.stride,registered=True,shared_pixmap=shared,scanout=False)
    finally:
        target.close()
        os.close(fd)


def draw(g,tex,target,pixmap,full,eager,clip):
    fb=I()
    g('GenFramebuffers',1,c.byref(fb))
    g('BindFramebuffer',0x8d40,fb.value)
    g('FramebufferTexture2D',0x8d40,0x8ce0,0xde1,tex[0],0)
    if g('CheckFramebufferStatus',0x8d40,ret=I)!=0x8cd5:
        raise RuntimeError('FBO')
    program=g('CreateProgram',ret=I)
    status=I()
    for kind,src in [(0x8b31,b'attribute vec2 p; varying vec2 uv; void main(){uv=p;gl_Position=vec4(p*2.-1.,0.,1.);}'),
                     (0x8b30,b'precision mediump float; varying vec2 uv; uniform sampler2D image; uniform float alpha; void main(){gl_FragColor=vec4(texture2D(image,uv).rgb,alpha);}')]:
        if pixmap:
            src=src.replace(b'.rgb',b'.bgr')
        sh=g('CreateShader',kind,ret=I)
        g('ShaderSource',sh,1,c.byref(S(src)),None)
        g('CompileShader',sh)
        g('GetShaderiv',sh,0x8b81,c.byref(status))
        if not status.value:
            raise RuntimeError('shader')
        g('AttachShader',program,sh)
    g('LinkProgram',program)
    g('GetProgramiv',program,0x8b82,c.byref(status))
    if not status.value:
        raise RuntimeError('link')
    g('UseProgram',program)
    pos=g('GetAttribLocation',program,b'p',ret=I)
    alpha=g('GetUniformLocation',program,b'alpha',ret=I)
    buf=I()
    g('GenBuffers',1,c.byref(buf))
    g('BindBuffer',0x8892,buf.value)
    points=(F*8)(0,0,1,0,0,1,1,1)
    _bind(c.CDLL('libGLESv2.so.2'),'glBufferData',None,I,c.c_ssize_t,P,I)(0x8892,c.sizeof(points),points,0x88e4)
    g('VertexAttribPointer',pos,2,0x1406,0,0,None)
    g('EnableVertexAttribArray',pos)
    g('BlendFunc',0x302,0x303)
    layers=[(0,0,W,H,1.),(70,780,1396,460,1.),geometry(0)]
    sources=[]
    for name,rect,color in zip(tex[1:],layers,(BG,BASE,TOP)):
        _,_,w,h,_=rect
        g('BindTexture',0xde1,name)
        for k in (0x2800,0x2801):
            g('TexParameteri',0xde1,k,0x2601)
        for k in (0x2802,0x2803):
            g('TexParameteri',0xde1,k,0x812f)
        if pixmap:
            from shared_pixmap import Source
            sources.append(Source(pixmap,rect,color))
        else:
            g('TexImage2D',0xde1,0,0x1908,w,h,0,0x1908,0x1401,bytes((*color,255))*(w*h))
    times=[]
    total=[]
    previous=None
    top=TOP
    for n in range(-6,120):
        if n%30==0:
            cool()
        layers[2]=geometry(n)
        start=time.perf_counter()
        area=damage(None if full else previous,layers[2])
        if clip:
            g('Enable',0x0c11)
            g('Scissor',*area)
        if sources:
            # During compositor-owned motion the client retains its geometry.
            # Commit at release, otherwise X reports spurious damage on every move.
            if eager or n in (60,119):
                sources[2].move(*layers[2][:2])
            if n in (30,60,90):
                top=(TOP[0]-n,TOP[1],TOP[2])
                sources[2].paint(top)
            pixmap.sync(pixmap.d,0)
        for index,(name,(x,y,w,h,a)) in enumerate(zip(tex[1:],layers)):
            g('Enable' if a<1 else 'Disable',0xbe2)
            g('BindTexture',0xde1,name)
            if sources:
                sources[index].update(g)
            g('Viewport',x,y,w,h)
            g('Uniform1f',alpha,a)
            g('DrawArrays',5,0,4)
        g('Finish')
        ms=1000*(time.perf_counter()-start)
        if g('GetError',ret=I) or ms>1000:
            raise RuntimeError('GL error or timeout')
        extra=check(target,layers[2],pixmap,area,top)
        previous=layers[2]
        if n>=0:
            times.append(ms)
            total.append(ms+extra)
    return dict(move=summary(times[:60]),ease=summary(times[60:]),verified=len(times),
                draw_and_copy=summary(total) if pixmap else None,full_copy=full,eager=eager,clip=clip,
                window_uploads=[src.uploads for src in sources])


if __name__=='__main__':
    import sys
    if sys.argv[1:] not in ([],['--shared'],['--full'],['--eager'],['--clip']):
        raise SystemExit(2)
    print(json.dumps(run(bool(sys.argv[1:]),sys.argv[1:]==["--full"],sys.argv[1:]==["--eager"],sys.argv[1:]==["--clip"])))
