"""One EGL GLES2 workload with synchronous timings. Prefer AGX render node via GBM."""
import ctypes as c
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys
import time


def sync_error(result, software):
    if result['gl_error']:
        return 'gl_error'
    if not software:
        if not result['opened_render'] or 'g11p' not in result['renderer'].lower():
            return 'unconfirmed_renderer'
        # JOB_TIMEOUT_MS in the pinned AGX driver. A slow return alone
        # cannot confirm a wedge. Stop and check the current kernel log.
        if result['sync_ms'] >= 5000:
            return 'possible_agx_timeout'
    return None


def _bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, list(args)
    return fn


def _attrs(*items):
    return (c.c_int * (len(items) + 1))(*items, 0x3038)


def _pick_render():
    for path in sorted(Path('/dev/dri').glob('renderD*')):
        driver = Path('/sys/class/drm') / path.name / 'device/driver'
        try:
            if driver.exists() and driver.resolve().name == 'agx':
                return path
        except OSError:
            continue
    return None


def _display(egl, software):
    ptr, i = c.c_void_p, c.c_int
    getplat = _bind(egl, 'eglGetPlatformDisplay', ptr, i, ptr, ptr)
    if software:
        os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
        os.environ.pop('GALLIUM_DRIVER', None)
        os.environ.pop('MESA_LOADER_DRIVER_OVERRIDE', None)
        dpy = getplat(0x31DD, None, None)  # SURFACELESS_MESA
        return dpy, None, None, None
    render = _pick_render()
    if render is None:
        dpy = _bind(egl, 'eglGetDisplay', ptr, ptr)(None)
        return dpy, None, None, None
    os.environ.setdefault('GALLIUM_DRIVER', 'asahi')
    os.environ.setdefault('MESA_LOADER_DRIVER_OVERRIDE', 'asahi')
    gbm = c.CDLL('libgbm.so.1')
    fd = os.open(render, os.O_RDWR)
    dev = _bind(gbm, 'gbm_create_device', ptr, i)(fd)
    if not dev:
        os.close(fd)
        raise RuntimeError('gbm')
    dpy = getplat(0x31D7, dev, None)  # GBM_KHR
    if not dpy:
        os.close(fd)
        raise RuntimeError('display')
    return dpy, fd, render.name, dev


def run(seconds, width, height, software=False, capture=False, clear_sync=False, linear=False, draw_sync=False, vbo=False):
    # Keep X11 from claiming the default EGL display when using the GPU path.
    target = None
    saved_display = os.environ.pop('DISPLAY', None)
    gbm_fd = None
    try:
        egl = c.CDLL('libEGL.so.1')
        gl = c.CDLL('libGLESv2.so.2')
        ptr, i, f, string = c.c_void_p, c.c_int, c.c_float, c.c_char_p

        def check(result, stage):
            if not result:
                raise RuntimeError(stage)
            return result

        display, gbm_fd, render_name, device = _display(egl, software)
        check(display, 'display')
        check(_bind(egl, 'eglInitialize', i, ptr, ptr, ptr)(display, None, None), 'initialize')
        cfg, count = ptr(), i()
        choose = _bind(egl, 'eglChooseConfig', i, ptr, ptr, ptr, i, ptr)
        options = [
            _attrs(0x3033, 1, 0x3040, 4, 0x3024, 8, 0x3023, 8, 0x3022, 8),
            _attrs(0x3033, 4, 0x3040, 4, 0x3024, 8, 0x3023, 8, 0x3022, 8),
            _attrs(0x3040, 4, 0x3024, 8, 0x3023, 8, 0x3022, 8),
        ]
        for opt in options:
            if choose(display, opt, c.byref(cfg), 1, c.byref(count)) and count.value:
                break
        else:
            raise RuntimeError('config')
        surface = _bind(egl, 'eglCreatePbufferSurface', ptr, ptr, ptr, ptr)(
            display, cfg, _attrs(0x3057, width, 0x3056, height))
        context = check(_bind(egl, 'eglCreateContext', ptr, ptr, ptr, ptr, ptr)(
            display, cfg, None, _attrs(0x3098, 2)), 'context')
        make = _bind(egl, 'eglMakeCurrent', i, ptr, ptr, ptr, ptr)
        if surface:
            check(make(display, surface, surface, context), 'make current')
        else:
            check(make(display, None, None, context), 'make current')
        if not surface or capture or linear:
            # Use the same texture target for software and AGX presentation.
            fb, tex = i(), i()
            _bind(gl, 'glGenFramebuffers', None, i, ptr)(1, c.byref(fb))
            _bind(gl, 'glGenTextures', None, i, ptr)(1, c.byref(tex))
            _bind(gl, 'glBindTexture', None, i, i)(0xDE1, tex.value)
            if linear:
                if not device:
                    raise RuntimeError('no AGX device')
                from linear import Target
                target = Target(egl, display, device, width, height)
            else:
                _bind(gl, 'glTexImage2D', None, i, i, i, i, i, i, i, i, ptr)(
                    0xDE1, 0, 0x1908, width, height, 0, 0x1908, 0x1401, None)
            _bind(gl, 'glBindFramebuffer', None, i, i)(0x8D40, fb.value)
            _bind(gl, 'glFramebufferTexture2D', None, i, i, i, i, i)(
                0x8D40, 0x8CE0, 0xDE1, tex.value, 0)
        status = _bind(gl, 'glCheckFramebufferStatus', i, i)(0x8D40)
        check(status == 0x8CD5, 'framebuffer')
        info = _bind(gl, 'glGetString', string, i)
        renderer = info(0x1F01).decode()
        program = _bind(gl, 'glCreateProgram', i)()
        for kind, src in [
            (0x8B31, b'attribute vec2 p; varying vec2 uv; void main(){uv=p; gl_Position=vec4(p,0.,1.);}'),
            (0x8B30, b'''precision mediump float;
            varying vec2 uv; uniform float t;
            void main(){
              vec2 z=uv;
              for(int j=0;j<12;j++) z=sin(z.yx*1.3+uv+t);
              gl_FragColor=vec4(t,0.5+0.5*z.x,0.5+0.5*z.y,1.);
            }''')]:
            shader = _bind(gl, 'glCreateShader', i, i)(kind)
            _bind(gl, 'glShaderSource', None, i, i, ptr, ptr)(shader, 1, c.byref(string(src)), None)
            _bind(gl, 'glCompileShader', None, i)(shader)
            ok = i()
            _bind(gl, 'glGetShaderiv', None, i, i, ptr)(shader, 0x8B81, c.byref(ok))
            check(ok.value, 'compile')
            _bind(gl, 'glAttachShader', None, i, i)(program, shader)
        _bind(gl, 'glLinkProgram', None, i)(program)
        _bind(gl, 'glGetProgramiv', None, i, i, ptr)(program, 0x8B82, c.byref(ok))
        check(ok.value, 'link')
        _bind(gl, 'glUseProgram', None, i)(program)
        pos = _bind(gl, 'glGetAttribLocation', i, i, string)(program, b'p')
        phase = _bind(gl, 'glGetUniformLocation', i, i, string)(program, b't')
        check(pos >= 0 and phase >= 0, 'locations')
        vertices = (f * 8)(-1, -1, 1, -1, -1, 1, 1, 1)
        if vbo:
            buf = i()
            _bind(gl, 'glGenBuffers', None, i, ptr)(1, c.byref(buf))
            check(buf.value, 'vertex buffer')
            _bind(gl, 'glBindBuffer', None, i, i)(0x8892, buf.value)
            _bind(gl, 'glBufferData', None, i, c.c_ssize_t, ptr, i)(
                0x8892, c.sizeof(vertices), vertices, 0x88E4)
        _bind(gl, 'glEnableVertexAttribArray', None, i)(pos)
        _bind(gl, 'glVertexAttribPointer', None, i, i, i, i, i, ptr)(pos, 2, 0x1406, 0, 0, None if vbo else vertices)
        _bind(gl, 'glViewport', None, i, i, i, i)(0, 0, width, height)
        uniform = _bind(gl, 'glUniform1f', None, i, f)
        draw = _bind(gl, 'glDrawArrays', None, i, i, i)
        finish = _bind(gl, 'glFinish', None)
        read = _bind(gl, 'glReadPixels', None, i, i, i, i, i, i, ptr)
        error = _bind(gl, 'glGetError', i)
        pixel = (c.c_ubyte * 4)()

        def frame(t):
            uniform(phase, t)
            draw(5, 0, 4)
            finish()

        check(error() == 0, 'setup')
        evidence = dict(renderer=renderer, opened_render=[render_name] if render_name else [],
                        target='pbuffer' if surface and not capture else 'texture_fbo', samples={})

        if target:
            evidence.update(target='linear_dmabuf', stride=target.stride)
            if 'g11p' not in renderer.lower():
                raise RuntimeError('unexpected renderer')

        def sample(stage, expected):
            # Distinguish a zero pixel from an untouched output buffer.
            pixel[:] = (17, 34, 51, 68)
            started = time.monotonic()
            if target:
                finish()
                data = target.pixels()
                off = 4*((height//2)*width + width//2)
                pixel[:] = data[off:off+4]
            else:
                read(width // 2, height // 2, 1, 1, 0x1908, 0x1401, pixel)
            evidence.setdefault('read_ms', {})[stage] = round(1000*(time.monotonic()-started), 3)
            evidence['samples'][stage] = list(pixel)
            gl_error = error()
            if gl_error:
                return dict(evidence, pixel_test=False, gl_error=gl_error, error=stage + '_gl_error')
            if any(abs(pixel[n] - v) > 3 for n, v in expected.items()):
                return dict(evidence, pixel_test=False, error=stage + '_readback')

        sync_start = time.monotonic()
        _bind(gl, 'glClearColor', None, f, f, f, f)(1., 0., 1., 1.)
        _bind(gl, 'glClear', None, i)(0x4000)
        if clear_sync or draw_sync:
            if draw_sync:
                uniform(phase, 0.2)
                draw(5, 0, 4)
            started = time.monotonic()
            finish()
            ended = time.monotonic()
            gl_error = error()
            return dict(evidence, vertex_source='vbo' if vbo else 'client',
                        sync_ms=round(1000*(ended-sync_start), 3), operation='draw' if draw_sync else 'clear',
                        finish_ms=round(1000*(ended-started), 3),
                        gl_error=gl_error, pixel_test=None, readback_attempted=False)
        failure = sample('clear', {0:255, 1:0, 2:255, 3:255})
        if failure:
            return failure
        for stage, t in [('low', 0.2), ('high', 0.8)]:
            frame(t)
            failure = sample(stage, {0:255*t, 3:255})
            if failure:
                return failure
        if capture:
            rgba = (c.c_ubyte * (width * height * 4))()
            if target:
                rgba = target.pixels()
            else:
                read(0, 0, width, height, 0x1908, 0x1401, rgba)
            check(error() == 0, 'frame_readback')
            stride = width * 4
            rows = [bytes(rgba[y:y+stride]) for y in range(0, len(rgba), stride)]
            return dict(evidence, pixel_test=True, rgba=b''.join(reversed(rows)))
        cpu = time.process_time()
        start = prev = time.perf_counter()
        times = []
        while prev - start < seconds:
            frame((len(times) % 101) / 100)
            now = time.perf_counter()
            times.append((now - prev) * 1000)
            prev = now
        check(error() == 0, 'render')
        elapsed = prev - start
        opened = set()
        for fd in Path('/proc/self/fd').glob('*'):
            try:
                path = os.readlink(fd)
            except OSError:
                continue
            if re.fullmatch(r'/dev/dri/renderD[0-9]+', path):
                opened.add(Path(path).name)
        if render_name:
            opened.add(render_name)
        return dict(opened_render=sorted(opened), renderer=renderer, version=info(0x1F02).decode(),
                    size=[width, height], frames=len(times), seconds=round(elapsed, 3),
                    fps=round(len(times) / elapsed, 2),
                    process_cpu_pct=round(100 * (time.process_time() - cpu) / elapsed, 1),
                    median_ms=round(statistics.median(times), 3),
                    p95_ms=round(sorted(times)[math.ceil(len(times) * 0.95) - 1], 3),
                    read_ms=evidence['read_ms'], pixel_test=True, pixel_readback='ok', target=evidence['target'], samples=evidence['samples'])
    finally:
        if target:
            target.close()
        if saved_display is not None:
            os.environ['DISPLAY'] = saved_display
        if gbm_fd is not None:
            try:
                os.close(gbm_fd)
            except OSError:
                pass


if __name__ == '__main__':
    args = sys.argv[1:]
    software = False
    if args and args[0] == '--software':
        software = True
        args = args[1:]
    vbo = args == ['--vbo', '--draw-sync']
    if vbo:
        args = args[1:]
    linear = args[:1] == ['--linear']
    if linear:
        args = args[1:]
        if software or args not in (['--clear-sync'], ['--draw-sync']):
            raise SystemExit('--linear requires AGX and --clear-sync or --draw-sync')
    if args in (['--clear-sync'], ['--draw-sync']):
        if not software and _pick_render() is None:
            raise SystemExit('no_agx_render_node')
        result = run(0, 160, 96, software=software, capture=True, linear=linear, vbo=vbo,
                     clear_sync=args[0]=='--clear-sync', draw_sync=args[0]=='--draw-sync')
        failure = sync_error(result, software)
        if failure:
            result['error'] = failure
        print(json.dumps(result))
        sys.exit(int(bool(failure)))
    else:
        print(json.dumps(run(*map(int, args), software=software)))
