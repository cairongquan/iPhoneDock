/* J210 XFWM4 4.20 GLX experiment. Only the final composited pixmap
 * passes through this adapter. Never install in the system library path. */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

/* Only the window manager uses the adapter. Do not pass it to launched apps. */
__attribute__((constructor)) static void local_only(void){unsetenv("LD_PRELOAD");}

typedef unsigned long Xid;
typedef struct {
    int width,height,xoffset,format;
    char *data;
    int order,unit,bit_order,pad,depth,stride,bits;
} Image;
extern int XGetGeometry(void*,Xid,Xid*,int*,int*,unsigned*,unsigned*,unsigned*,unsigned*);
extern Image *XGetImage(void*,Xid,int,int,unsigned,unsigned,Xid,int);
extern int XDestroyImage(Image*);
extern void glTexImage2D(unsigned,int,int,int,int,int,unsigned,unsigned,const void*);
extern void glTexSubImage2D(unsigned,int,int,int,int,int,unsigned,unsigned,const void*);
/* XFWM4 uses one root texture in GLX mode. Retain the preceding XImage
 * only in process memory. Always invalidate it on drawable changes. */
static Image *previous;
static void invalidate(void){
    if (previous) XDestroyImage(previous);
    previous=NULL;
}
static unsigned target;
static Xid create(void *display,void *config,Xid pixmap,const int *attrs){
    (void)display; (void)config;
    if (!attrs || attrs[0]!=0x20d6 || (attrs[1]!=0x20dd && attrs[1]!=0x20dc)) abort();
    invalidate();
    target=attrs[1]==0x20dd ? 0x84f5 : 0x0de1;
    return pixmap;
}
static void upload(void *d,Xid pix,int buffer,const int *attrs){
    (void)buffer; (void)attrs;
    Xid root;
    int x,y;
    unsigned w,h,border,depth;
    if (!XGetGeometry(d,pix,&root,&x,&y,&w,&h,&border,&depth) ||
        !w || !h || w>4096 || h>4096 || depth!=24) abort();
    Image *im=XGetImage(d,pix,0,0,w,h,0xffffff,2);
    if (!im || !im->data || im->order || im->bits!=32 || im->stride!=(int)w*4) abort();
    unsigned begin=0,end=h;
    if (!previous || previous->width!=(int)w || previous->height!=(int)h) {
        glTexImage2D(target,0,0x1907,w,h,0,0x80e1,0x1401,im->data);
    } else {
        size_t len=im->stride;
        while (begin<end && !memcmp(previous->data+begin*len,im->data+begin*len,len)) begin++;
        while (begin<end && !memcmp(previous->data+(end-1)*len,im->data+(end-1)*len,len)) end--;
        if (end>begin) {
            glTexSubImage2D(target,0,0,begin,w,end-begin,0x80e1,0x1401,im->data+begin*len);
            static int partial;
            if (end-begin<h && !partial++) fprintf(stderr,"J210 partial %u/%u rows\n",end-begin,h);
        }
    }
    static int seen;
    if (!seen++) fprintf(stderr,"J210 GL upload %ux%u target %x\n",w,h,target);
    invalidate();
    previous=im;
}
static void release(void *d,Xid pix,int b){(void)d;(void)pix;(void)b;}
static void destroy(void *d,Xid pix){(void)d;(void)pix;invalidate();}
__typeof__(&create) epoxy_glXCreatePixmap=create;
__typeof__(&upload) epoxy_glXBindTexImageEXT=upload;
__typeof__(&release) epoxy_glXReleaseTexImageEXT=release;
__typeof__(&destroy) epoxy_glXDestroyPixmap=destroy;
