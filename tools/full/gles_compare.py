"""Reproduce the WebGL probe with the same GLSL ES, VBO and readback in native EGL."""
import ctypes as c
import json
import os
from pathlib import Path
import re
import sys
from scene import _attrs, _bind


def shaders(source):
    v = re.search(r"shader\(gl.VERTEX_SHADER, '([^']+)'\)", source)
    f = re.search(r"shader\(gl.FRAGMENT_SHADER, `([^`]+)`\)", source)
    if not v or not f:
        raise ValueError('expected WebGL shaders')
    return v[1].encode(), f[1].encode()


def run(backend, target):
    if backend=='cpu':
        os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
    elif not (os.getenv('GALLIUM_DRIVER')=='zink' and os.getenv('VK_DRIVER_FILES')):
        raise RuntimeError('launch via GPU session')
    egl=c.CDLL('libEGL.so.1')
    gl=c.CDLL('libGLESv2.so.2')
    i,p,f,s=c.c_int,c.c_void_p,c.c_float,c.c_char_p
    def call(name,*args,ret=None):
        types=[f if isinstance(a,float) else s if isinstance(a,bytes) else i
               if isinstance(a,int) else p for a in args]
        return _bind(gl,'gl'+name,ret,*types)(*args)
    dpy=_bind(egl,'eglGetPlatformDisplay',p,i,p,p)(0x31DD,None,None)
    if not dpy or not _bind(egl,'eglInitialize',i,p,p,p)(dpy,None,None):
        raise RuntimeError('EGL initialization')
    cfg,count=p(),i()
    attrs=_attrs(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8)
    if not _bind(egl,'eglChooseConfig',i,p,p,p,i,p)(dpy,attrs,c.byref(cfg),1,c.byref(count)) or count.value!=1:
        raise RuntimeError('EGL config')
    surface=_bind(egl,'eglCreatePbufferSurface',p,p,p,p)(dpy,cfg,_attrs(0x3057,640,0x3056,384))
    ctx=_bind(egl,'eglCreateContext',p,p,p,p,p)(dpy,cfg,None,_attrs(0x3098,2))
    if not surface or not ctx or not _bind(egl,'eglMakeCurrent',i,p,p,p,p)(dpy,surface,surface,ctx):
        raise RuntimeError('EGL context')
    renderer=call('GetString',0x1F01,ret=s).decode()
    if backend=='agx':
        if 'zink' not in renderer or 'Apple A12' not in renderer or not any(
                fd.resolve()==Path('/dev/dri/renderD128') for fd in Path('/proc/self/fd').glob('*')):
            raise RuntimeError('unconfirmed AGX')
    elif 'llvmpipe' not in renderer:
        raise RuntimeError('unconfirmed CPU')
    switch=target in ('vao','vao_rebind')
    if target=='texture' or switch:
        fb,tex=i(),i()
        call('GenFramebuffers',1,c.byref(fb))
        call('GenTextures',1,c.byref(tex))
        call('BindTexture',0xDE1,tex.value)
        call('TexImage2D',0xDE1,0,0x1908,640,384,0,0x1908,0x1401,None)
        call('BindFramebuffer',0x8D40,fb.value)
        call('FramebufferTexture2D',0x8D40,0x8CE0,0xDE1,tex.value,0)
    if call('CheckFramebufferStatus',0x8D40,ret=i)!=0x8CD5:
        raise RuntimeError('framebuffer')
    program=call('CreateProgram',ret=i)
    status=i()
    for kind,code in zip((0x8B31,0x8B30),shaders(Path('webgl.html').read_text())):
        shader=call('CreateShader',kind,ret=i)
        call('ShaderSource',shader,1,c.byref(s(code)),None)
        call('CompileShader',shader)
        call('GetShaderiv',shader,0x8B81,c.byref(status))
        if not status.value:
            raise RuntimeError('GLSL')
        call('AttachShader',program,shader)
    call('LinkProgram',program)
    call('GetProgramiv',program,0x8B82,c.byref(status))
    if not status.value:
        raise RuntimeError('link')
    call('UseProgram',program)
    vertex=call('GetAttribLocation',program,b'vertex',ret=i)
    shift=call('GetUniformLocation',program,b'shift',ret=i)
    if switch:
        if b'GL_OES_vertex_array_object' not in call('GetString',0x1F03,ret=s).split():
            raise RuntimeError('missing GLES VAO support')
        lookup=_bind(egl,'eglGetProcAddress',p,s)
        gen=lookup(b'glGenVertexArraysOES')
        bind=lookup(b'glBindVertexArrayOES')
        if not gen or not bind:
            raise RuntimeError('VAO entry points')
        vaos=(c.c_uint*2)()
        c.CFUNCTYPE(None,i,p)(gen)(2,vaos)
        if not all(vaos) or vaos[0]==vaos[1]:
            raise RuntimeError('VAO creation')
        bind_vao=c.CFUNCTYPE(None,c.c_uint)(bind)
        bind_vao(vaos[0])
    buf=i()
    call('GenBuffers',1,c.byref(buf))
    call('BindBuffer',0x8892,buf.value)
    vertices=(f*6)(-1,-1,3,-1,-1,3)
    _bind(gl,'glBufferData',None,i,c.c_ssize_t,p,i)(0x8892,c.sizeof(vertices),vertices,0x88E4)
    call('VertexAttribPointer',vertex,2,0x1406,0,0,None)
    call('EnableVertexAttribArray',vertex)
    if switch:
        # The second VAO uses a degenerate triangle. A stale binding cannot
        # produce the reference gradient after a transparent clear.
        bind_vao(vaos[1])
        other=i()
        call('GenBuffers',1,c.byref(other))
        call('BindBuffer',0x8892,other.value)
        _bind(gl,'glBufferData',None,i,c.c_ssize_t,p,i)(0x8892,c.sizeof(vertices),(f*6)(),0x88E4)
        call('VertexAttribPointer',vertex,2,0x1406,0,0,None)
        call('EnableVertexAttribArray',vertex)
        call('BindBuffer',0x8892,buf.value)
    call('Viewport',0,0,640,384)
    result=dict(target=target,renderer=renderer,verified=0)
    for n in range(120):
        if switch:
            call('Clear',0x4000)
            bind_vao(vaos[1])
            call('DrawArrays',4,0,3)
            blank=(c.c_ubyte*4)()
            call('ReadPixels',16,128,1,1,0x1908,0x1401,blank)
            if any(blank):
                return dict(result,error='stale_triangle',pixel=list(blank))
            bind_vao(vaos[0])
            if target=='vao_rebind':
                call('VertexAttribPointer',vertex,2,0x1406,0,0,None)
        call('Uniform1f',shift,float(n))
        call('DrawArrays',4,0,3)
        pixel=(c.c_ubyte*4)()
        call('ReadPixels',16,128,1,1,0x1908,0x1401,pixel)
        error=call('GetError',ret=i)
        if error or pixel[3]!=255 or any(abs(a-b)>1 for a,b in zip(pixel,(16+n,64,153))):
            return dict(result,error='readback',gl_error=error,pixel=list(pixel))
        result['verified']+=1
    return result


if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('cpu','agx') or sys.argv[2] not in ('texture','pbuffer','vao','vao_rebind'):
        raise SystemExit(2)
    print(json.dumps(run(*sys.argv[1:])))
