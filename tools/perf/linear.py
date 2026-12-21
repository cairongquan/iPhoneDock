"""One-process GBM linear ABGR8888 or XRGB8888 target. Only map our own exported buffer."""
import ctypes as c
import fcntl
import mmap
import os
import struct

from scene import _attrs, _bind


class Target:
    def __init__(self, egl, display, device, width, height, *, scanout=False):
        self.w, self.h = width, height
        ptr, i = c.c_void_p, c.c_int
        gbm = c.CDLL('libgbm.so.1')
        fmt = int.from_bytes(b'XR24' if scanout else b'AB24', 'little')
        self.format = fmt
        if scanout:
            # GBM_BO_USE_LINEAR may report INVALID here. Require explicit LINEAR.
            bo = _bind(gbm, 'gbm_bo_create_with_modifiers2', ptr, ptr, i, i, i, ptr, i, i)(
                device, width, height, fmt, c.byref(c.c_uint64(0)), 1, 4)
        else:
            bo = _bind(gbm, 'gbm_bo_create', ptr, ptr, i, i, i, i)(
                device, width, height, fmt, 4 | 16)
        if not bo:
            raise RuntimeError('linear allocation')
        modifier = _bind(gbm, 'gbm_bo_get_modifier', c.c_uint64, ptr)(bo)
        if modifier != 0:
            raise RuntimeError('nonlinear modifier ' + hex(modifier))
        self.stride = _bind(gbm, 'gbm_bo_get_stride', i, ptr)(bo)
        self.fd = _bind(gbm, 'gbm_bo_get_fd', i, ptr)(bo)
        if self.fd < 0 or self.stride < width*4:
            raise RuntimeError('export')
        get = _bind(egl, 'eglGetProcAddress', ptr, c.c_char_p)
        def proc(name, result, *args):
            addr = get(name)
            if not addr:
                raise RuntimeError(name.decode())
            return c.CFUNCTYPE(result, *args)(addr)
        attrs = _attrs(0x3057,width,0x3056,height,0x3271,fmt,0x3272,self.fd,
                       0x3273,0,0x3274,self.stride,0x3443,0,0x3444,0)
        image = proc(b'eglCreateImageKHR', ptr, ptr, ptr, i, ptr, ptr)(
            display, None, 0x3270, None, attrs)
        if not image:
            raise RuntimeError('import ' + hex(_bind(egl, 'eglGetError', i)()))
        proc(b'glEGLImageTargetTexture2DOES', None, i, ptr)(0x0DE1, image)
        self.mapping = mmap.mmap(self.fd, self.stride*height, flags=mmap.MAP_SHARED,
                                 prot=mmap.PROT_READ)

    def pixels(self):
        # DMA_BUF_IOCTL_SYNC: begin/end CPU read access after glFinish.
        fcntl.ioctl(self.fd, 0x40086200, struct.pack('Q', 1))
        try:
            return b''.join(self.mapping[y*self.stride:y*self.stride+4*self.w]
                            for y in range(self.h))
        finally:
            fcntl.ioctl(self.fd, 0x40086200, struct.pack('Q', 5))

    def close(self):
        self.mapping.close()
        os.close(self.fd)
