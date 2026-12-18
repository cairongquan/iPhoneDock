"""One EGL pbuffer, fixed GLES2 workload, synchronous timings, no desktop capture."""
import ctypes as c
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
import time


def run(seconds, width, height):
    egl = c.CDLL('libEGL.so.1')
    gl = c.CDLL('libGLESv2.so.2')
    ptr, i, f, string = c.c_void_p, c.c_int, c.c_float, c.c_char_p

    def bind(lib, name, result, *args):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = result, args
        return fn

    def check(result, stage):
        if not result:
            raise RuntimeError(stage)
        return result

    def attrs(*items):
        return (i * (len(items)+1))(*items, 0x3038)

    display = check(bind(egl, 'eglGetDisplay', ptr, ptr)(None), 'display')
    check(bind(egl, 'eglInitialize', i, ptr, ptr, ptr)(display, None, None), 'initialize')
    cfg, count = ptr(), i()
    # Pbuffer, ES2, RGB888
    options = attrs(0x3033, 1, 0x3040, 4, 0x3024, 8, 0x3023, 8, 0x3022, 8)
    choose = bind(egl, 'eglChooseConfig', i, ptr, ptr, ptr, i, ptr)
    check(choose(display, options, c.byref(cfg), 1, c.byref(count)) and count.value, 'config')
    surface = bind(egl, 'eglCreatePbufferSurface', ptr, ptr, ptr, ptr)(
        display, cfg, attrs(0x3057, width, 0x3056, height))
    check(surface, 'pbuffer')
    context = bind(egl, 'eglCreateContext', ptr, ptr, ptr, ptr, ptr)(
        display, cfg, None, attrs(0x3098, 2))
    check(context, 'context')
    check(bind(egl, 'eglMakeCurrent', i, ptr, ptr, ptr, ptr)(
        display, surface, surface, context), 'make current')
    info = bind(gl, 'glGetString', string, i)
    renderer = info(0x1F01).decode()
    program = bind(gl, 'glCreateProgram', i)()
    for kind, src in [
        (0x8B31, b'attribute vec2 p; varying vec2 uv; void main(){uv=p; gl_Position=vec4(p,0.,1.);}'),
        (0x8B30, b'''precision mediump float;
        varying vec2 uv; uniform float t;
        void main(){
          vec2 z=uv;
          for(int j=0;j<12;j++) z=sin(z.yx*1.3+uv+t);
          gl_FragColor=vec4(t,0.5+0.5*z.x,0.5+0.5*z.y,1.);
        }''')]:
        shader = bind(gl, 'glCreateShader', i, i)(kind)
        bind(gl, 'glShaderSource', None, i, i, ptr, ptr)(shader, 1, c.byref(string(src)), None)
        bind(gl, 'glCompileShader', None, i)(shader)
        ok = i()
        bind(gl, 'glGetShaderiv', None, i, i, ptr)(shader, 0x8B81, c.byref(ok))
        check(ok.value, 'compile')
        bind(gl, 'glAttachShader', None, i, i)(program, shader)
    bind(gl, 'glLinkProgram', None, i)(program)
    bind(gl, 'glGetProgramiv', None, i, i, ptr)(program, 0x8B82, c.byref(ok))
    check(ok.value, 'link')
    bind(gl, 'glUseProgram', None, i)(program)
    pos = bind(gl, 'glGetAttribLocation', i, i, string)(program, b'p')
    phase = bind(gl, 'glGetUniformLocation', i, i, string)(program, b't')
    check(pos >= 0 and phase >= 0, 'locations')
    vertices = (f * 8)(-1, -1, 1, -1, -1, 1, 1, 1)
    bind(gl, 'glEnableVertexAttribArray', None, i)(pos)
    bind(gl, 'glVertexAttribPointer', None, i, i, i, i, i, ptr)(pos, 2, 0x1406, 0, 0, vertices)
    bind(gl, 'glViewport', None, i, i, i, i)(0, 0, width, height)
    uniform = bind(gl, 'glUniform1f', None, i, f)
    draw = bind(gl, 'glDrawArrays', None, i, i, i)
    finish = bind(gl, 'glFinish', None)
    read = bind(gl, 'glReadPixels', None, i, i, i, i, i, i, ptr)
    error = bind(gl, 'glGetError', i)
    pixel = (c.c_ubyte * 4)()

    def frame(t):
        uniform(phase, t)
        draw(5, 0, 4)
        finish()

    for t in (0.2, 0.8):
        frame(t)
        read(width//2, height//2, 1, 1, 0x1908, 0x1401, pixel)
        check(error() == 0 and abs(pixel[0]-255*t) <= 3 and pixel[3] == 255, 'pixel')
    cpu = time.process_time()
    start = prev = time.perf_counter()
    times = []
    while prev-start < seconds:
        frame((len(times) % 101)/100)
        now = time.perf_counter()
        times.append((now-prev)*1000)
        prev = now
    check(error() == 0, 'render')
    elapsed = prev-start
    opened = set()
    for fd in Path('/proc/self/fd').glob('*'):
        try:
            path = os.readlink(fd)
        except OSError:
            continue
        if re.fullmatch('/dev/dri/renderD[0-9]+', path):
            opened.add(Path(path).name)
    return dict(opened_render=sorted(opened), renderer=renderer, version=info(0x1F02).decode(), size=[width, height],
                frames=len(times), seconds=round(elapsed, 3), fps=round(len(times)/elapsed, 2),
                process_cpu_pct=round(100*(time.process_time()-cpu)/elapsed, 1),
                median_ms=round(statistics.median(times), 3),
                p95_ms=round(sorted(times)[math.ceil(len(times)*0.95)-1], 3), pixel_test=True)


if __name__ == '__main__':
    print(json.dumps(run(*map(int, sys.argv[1:]))))
