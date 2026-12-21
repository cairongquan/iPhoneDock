"""Validate an owned DMA-BUF as an MIT-SHM 1.2 pixmap on private Xvfb only."""
import ctypes as c
import os
import re
from scene import _bind


class Pixmap:
    def __init__(self,target):
        if not re.fullmatch(r':[1-9]\d{1,2}',os.getenv('DISPLAY','')) or os.getenv('J210_VIRTUAL')!='1':
            raise RuntimeError('requires private display')
        if target.stride!=4*target.w or target.format!=int.from_bytes(b'XR24','little'):
            raise ValueError('layout')
        p,u,i=c.c_void_p,c.c_uint,c.c_int
        x=c.CDLL('libX11.so.6')
        bridge=c.CDLL('libX11-xcb.so.1')
        xcb=c.CDLL('libxcb.so.1')
        shm=c.CDLL('libxcb-shm.so.0')
        self.d=_bind(x,'XOpenDisplay',p,c.c_char_p)(None)
        if not self.d:
            raise RuntimeError('display')
        conn=_bind(bridge,'XGetXCBConnection',p,p)(self.d)
        gen=_bind(xcb,'xcb_generate_id',u,p)
        root=_bind(x,'XDefaultRootWindow',c.c_ulong,p)(self.d)
        seg=gen(conn)
        self.pix=gen(conn)
        def checked(cookie):
            error=_bind(xcb,'xcb_request_check',p,p,u)(conn,cookie)
            if error:
                raise RuntimeError('MIT-SHM X error '+str(c.c_ubyte.from_address(error+1).value))
        # xcb takes ownership of the duplicated descriptor.
        checked(_bind(shm,'xcb_shm_attach_fd_checked',u,p,u,i,c.c_uint8)(conn,seg,os.dup(target.fd),0))
        checked(_bind(shm,'xcb_shm_create_pixmap_checked',u,p,u,u,c.c_uint16,c.c_uint16,c.c_uint8,u,u)(
            conn,self.pix,root,target.w,target.h,24,seg,0))
        if (_bind(x,'XDisplayWidth',i,p,i)(self.d,0)<target.w or
            _bind(x,'XDisplayHeight',i,p,i)(self.d,0)<target.h):
            raise RuntimeError('Xvfb must cover target')
        self.window=_bind(x,'XCreateSimpleWindow',c.c_ulong,p,c.c_ulong,i,i,u,u,u,c.c_ulong,c.c_ulong)(
            self.d,root,0,0,target.w,target.h,0,0,0)
        _bind(x,'XMapWindow',i,p,c.c_ulong)(self.d,self.window)
        self.gc=_bind(x,'XCreateGC',p,p,c.c_ulong,c.c_ulong,p)(self.d,self.window,0,None)
        self.copy=_bind(x,'XCopyArea',i,p,c.c_ulong,c.c_ulong,p,i,i,u,u,i,i)
        self.sync=_bind(x,'XSync',i,p,i)
        self.grab=_bind(x,'XGetImage',p,p,c.c_ulong,i,i,u,u,c.c_ulong,i)
        self.get=_bind(x,'XGetPixel',c.c_ulong,p,i,i)
        self.destroy=_bind(x,'XDestroyImage',i,p)
        self.close_display=_bind(x,'XCloseDisplay',i,p)

    def publish(self,rect):
        x,y,w,h=rect
        self.copy(self.d,self.pix,self.window,self.gc,x,y,w,h,x,y)
        self.sync(self.d,0)

    def pixel(self,x,y,window=False):
        img=self.grab(self.d,self.window if window else self.pix,x,y,1,1,0xffffff,2)
        if not img:
            raise RuntimeError('no pixel')
        try:
            return (self.get(img,0,0)&0xffffff).to_bytes(3,'big')
        finally:
            self.destroy(img)

    def close(self):
        self.close_display(self.d)


class Image(c.Structure):
    _fields_=[(field,c.c_int) for field in ('width','height','offset','format')]+[
        ('data',c.c_void_p)]+[(field,c.c_int) for field in ('order','unit','bitorder','pad','depth','stride','bits')]


class Source:
    """An owned XComposite redirected client. Never redirect the user's root."""
    def __init__(self,display,rect,color):
        self.d=display.d
        self.output=display
        x=c.CDLL('libX11.so.6')
        comp=c.CDLL('libXcomposite.so.1')
        dmg=c.CDLL('libXdamage.so.1')
        p,u,i=c.c_void_p,c.c_ulong,c.c_int
        event,error=i(),i()
        if not _bind(dmg,'XDamageQueryExtension',i,p,p,p)(self.d,c.byref(event),c.byref(error)):
            raise RuntimeError('missing DAMAGE')
        self.event=event.value
        root=_bind(x,'XDefaultRootWindow',u,p)(self.d)
        x0,y0,self.w,self.h,_=rect
        self.win=_bind(x,'XCreateSimpleWindow',u,p,u,i,i,i,i,i,u,u)(
            self.d,root,x0,y0,self.w,self.h,0,0,int.from_bytes(bytes(color),'big'))
        _bind(comp,'XCompositeRedirectWindow',None,p,u,i)(self.d,self.win,1)
        _bind(x,'XMapWindow',i,p,u)(self.d,self.win)
        self.pix=_bind(comp,'XCompositeNameWindowPixmap',u,p,u)(self.d,self.win)
        self.damage=_bind(dmg,'XDamageCreate',u,p,u,i)(self.d,self.pix,3)
        self.subtract=_bind(dmg,'XDamageSubtract',None,p,u,u,u)
        self.pending=_bind(x,'XCheckTypedWindowEvent',i,p,u,i,p)
        self.move_window=_bind(x,'XMoveWindow',i,p,u,i,i)
        self.background=_bind(x,'XSetWindowBackground',i,p,u,u)
        self.clear=_bind(x,'XClearWindow',i,p,u)
        self.uploads=0

    def move(self,x,y):
        self.move_window(self.d,self.win,x,y)

    def paint(self,color):
        self.background(self.d,self.win,int.from_bytes(bytes(color),'big'))
        self.clear(self.d,self.win)

    def update(self,g):
        event=(c.c_long*24)()
        changed=False
        while self.pending(self.d,self.pix,self.event,event):
            changed=True
        if not changed and self.uploads:
            return
        self.subtract(self.d,self.damage,0,0)
        image=self.output.grab(self.d,self.pix,0,0,self.w,self.h,0xffffff,2)
        if not image:
            raise RuntimeError('window image')
        try:
            im=c.cast(image,c.POINTER(Image)).contents
            if (im.depth,im.bits,im.order,im.stride)!=(24,32,0,self.w*4) or not im.data:
                raise RuntimeError('unexpected window layout')
            # XRGB8888, swizzled in the fragment shader. Ignore unused alpha.
            g('TexImage2D',0xde1,0,0x1908,self.w,self.h,0,0x1908,0x1401,c.c_void_p(im.data))
            self.uploads+=1
        finally:
            self.output.destroy(image)
