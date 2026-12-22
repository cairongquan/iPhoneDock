/* Private XFWM4 experiment. Read only XDamage rectangles from the composited
 * pixmap. Private display or explicit J210_LIVE_DAMAGE=1. No installation. */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
typedef unsigned long Xid;
typedef struct { short x,y; unsigned short width,height; } Rect;
typedef struct {
    int width,height,xoffset,format;
    char *data;
    int order,unit,bit_order,pad,depth,stride,bits;
} Image;
extern int XGetGeometry(void*,Xid,Xid*,int*,int*,unsigned*,unsigned*,unsigned*,unsigned*);
extern Image *XGetImage(void*,Xid,int,int,unsigned,unsigned,Xid,int);
extern int XDestroyImage(Image*);
extern int XFree(void*);
extern int XDamageQueryExtension(void*,int*,int*);
extern Xid XDamageCreate(void*,Xid,int);
extern void XDamageDestroy(void*,Xid);
extern void XDamageSubtract(void*,Xid,Xid,Xid);
extern Xid XFixesCreateRegion(void*,const Rect*,int);
extern void XFixesDestroyRegion(void*,Xid);
extern Rect *XFixesFetchRegion(void*,Xid,int*);
extern void glTexImage2D(unsigned,int,int,int,int,int,unsigned,unsigned,const void*);
extern void glTexSubImage2D(unsigned,int,int,int,int,int,unsigned,unsigned,const void*);
static void *display;
static Xid drawable,damage,region;
static unsigned target,width,height;
static unsigned long calls,bytes;
static void invalidate(void) {
    if(damage) XDamageDestroy(display,damage);
    if(region) XFixesDestroyRegion(display,region);
    damage=region=drawable=0;
    width=height=0;
}
static Xid create(void *d,void *config,Xid pixmap,const int *attrs) {
    (void)config;
    const char *name=getenv("DISPLAY");
    const char *virtual=getenv("J210_VIRTUAL");
    const char *live=getenv("J210_LIVE_DAMAGE");
    if(!name || !((virtual && !strcmp(virtual,"1") && name[0]==':' && atoi(name+1)>=10) ||
                  (live && !strcmp(live,"1") && !strcmp(name,":0")))) abort();
    if(!attrs || attrs[0]!=0x20d6 || (attrs[1]!=0x20dd && attrs[1]!=0x20dc)) abort();
    invalidate();display=d;
    target=attrs[1]==0x20dd?0x84f5:0x0de1;
    return pixmap;
}
static Image *image(void *d,Xid pix,int x,int y,unsigned w,unsigned h) {
    Image *im=XGetImage(d,pix,x,y,w,h,0xffffff,2);
    if(!im || !im->data || im->order || im->bits!=32 || im->stride!=(int)w*4) abort();
    bytes+=(unsigned long)w*h*4;
    return im;
}
static void upload(void *d,Xid pix,int buffer,const int *attrs) {
    (void)buffer;(void)attrs;
    Xid root;int x,y;unsigned w,h,border,depth;
    if(!XGetGeometry(d,pix,&root,&x,&y,&w,&h,&border,&depth) ||
       !w || !h || w>4096 || h>4096 || depth!=24) abort();
    if(drawable!=pix || width!=w || height!=h) {
        invalidate();display=d;drawable=pix;width=w;height=h;
        int event,error;
        if(!XDamageQueryExtension(d,&event,&error)) abort();
        damage=XDamageCreate(d,pix,3);region=XFixesCreateRegion(d,NULL,0);
        Image *im=image(d,pix,0,0,w,h);
        glTexImage2D(target,0,0x1907,w,h,0,0x80e1,0x1401,im->data);
        XDestroyImage(im);
        XDamageSubtract(d,damage,0,region);
    } else {
        XDamageSubtract(d,damage,0,region);
        int count=0;Rect *rects=XFixesFetchRegion(d,region,&count);
        if(count<0 || (count && !rects)) abort();
        for(int i=0;i<count;i++) {
            Rect r=rects[i];
            if(r.x<0 || r.y<0 || !r.width || !r.height ||
               (unsigned)r.x+r.width>w || (unsigned)r.y+r.height>h) abort();
            Image *im=image(d,pix,r.x,r.y,r.width,r.height);
            glTexSubImage2D(target,0,r.x,r.y,r.width,r.height,0x80e1,0x1401,im->data);
            XDestroyImage(im);
        }
        if(rects) XFree(rects);
    }
    fprintf(stderr,"DAMAGE_UPLOAD %lu %lu\n",++calls,bytes);
}
static void release(void *d,Xid pix,int b){(void)d;(void)pix;(void)b;}
static void destroy(void *d,Xid pix){(void)d;(void)pix;invalidate();}
__typeof__(&create) epoxy_glXCreatePixmap=create;
__typeof__(&upload) epoxy_glXBindTexImageEXT=upload;
__typeof__(&release) epoxy_glXReleaseTexImageEXT=release;
__typeof__(&destroy) epoxy_glXDestroyPixmap=destroy;
