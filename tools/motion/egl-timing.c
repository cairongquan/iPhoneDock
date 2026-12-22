/* Passive timing for a private Weston process. No graphics state changes. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define CAP 4096
static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
static struct samples { const char *name; unsigned count; double values[CAP]; } stats[]={
    {"eglSwapBuffers",0,{0}}, {"glReadPixels",0,{0}}, {"glFinish",0,{0}}, {"glFlush",0,{0}}, {"swap_damage_ext",0,{0}}, {"swap_damage_khr",0,{0}}, {"draw_arrays",0,{0}}, {"draw_elements",0,{0}}, {"texture_upload",0,{0}}};
static int (*swap_real)(void *,void *);
static void (*read_real)(int,int,int,int,unsigned,unsigned,void *);
static void (*finish_real)(void);
static void (*flush_real)(void);
static void (*arrays_real)(unsigned,int,int);
static void (*elements_real)(unsigned,int,unsigned,const void *);
static void (*upload_real)(unsigned,int,int,int,int,int,unsigned,unsigned,const void *);
static int (*ext_real)(void *,void *,const int *,int);
static int (*khr_real)(void *,void *,const int *,int);
/* Resolve the underlying library without recursing through this wrapper. */
static void *lookup(void *handle,const char *name) {
    void *(*real)(void *,const char *)=dlvsym(RTLD_NEXT,"dlsym","GLIBC_2.17");
    if(!real) abort();
    return real(handle,name);
}
static void *symbol(const char *name,const char *library) {
    void *p=lookup(RTLD_NEXT,name);
    if(!p) {
        void *handle=dlopen(library,RTLD_LAZY|RTLD_LOCAL);
        if(handle) p=lookup(handle,name);
    }
    return p;
}
static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000.+t.tv_nsec/1e6;
}
static void record(unsigned i,double ms) {
    pthread_mutex_lock(&lock);
    unsigned n=stats[i].count++;
    if(n<CAP) stats[i].values[n]=ms;
    fprintf(stderr,"EGL_TIMING_SAMPLE %s %u %.6f\n",stats[i].name,n+1,ms);
    pthread_mutex_unlock(&lock);
}
int eglSwapBuffers(void *d,void *s) {
    if(!swap_real) swap_real=symbol("eglSwapBuffers","libEGL.so.1");
    if(!swap_real) abort();
    double t=now(); int result=swap_real(d,s); record(0,now()-t); return result;
}
void glReadPixels(int x,int y,int w,int h,unsigned format,unsigned type,void *data) {
    if(!read_real) read_real=symbol("glReadPixels","libGLESv2.so.2");
    if(!read_real) abort();
    double t=now(); read_real(x,y,w,h,format,type,data); record(1,now()-t);
}
void glFinish(void) {
    if(!finish_real) finish_real=symbol("glFinish","libGLESv2.so.2");
    if(!finish_real) abort();
    double t=now(); finish_real(); record(2,now()-t);
}
void glFlush(void) {
    if(!flush_real) flush_real=symbol("glFlush","libGLESv2.so.2");
    if(!flush_real) abort();
    double t=now();flush_real();record(3,now()-t);
}
static int swap_ext(void *d,void *surface,const int *rects,int n) {
    double t=now();int r=ext_real(d,surface,rects,n);record(4,now()-t);return r;
}
static int swap_khr(void *d,void *surface,const int *rects,int n) {
    double t=now();int r=khr_real(d,surface,rects,n);record(5,now()-t);return r;
}
void glDrawArrays(unsigned mode,int first,int count) {
    if(!arrays_real) arrays_real=symbol("glDrawArrays","libGLESv2.so.2");
    if(!arrays_real) abort();
    double t=now();arrays_real(mode,first,count);record(6,now()-t);
}
void glDrawElements(unsigned mode,int count,unsigned type,const void *indices) {
    if(!elements_real) elements_real=symbol("glDrawElements","libGLESv2.so.2");
    if(!elements_real) abort();
    double t=now();elements_real(mode,count,type,indices);record(7,now()-t);
}
void glTexSubImage2D(unsigned target,int level,int x,int y,int w,int h,unsigned format,unsigned type,const void *data) {
    if(!upload_real) upload_real=symbol("glTexSubImage2D","libGLESv2.so.2");
    if(!upload_real) abort();
    double t=now();upload_real(target,level,x,y,w,h,format,type,data);record(8,now()-t);
}
void *eglGetProcAddress(const char *name) {
    void *(*real)(const char *)=symbol("eglGetProcAddress","libEGL.so.1");
    if(!real) abort();
    void *p=real(name);
    if(!p) return p;
    if(!strcmp(name,"eglSwapBuffers")) {swap_real=p;return eglSwapBuffers;}
    if(!strcmp(name,"glReadPixels")) {read_real=p;return glReadPixels;}
    if(!strcmp(name,"glFinish")) {finish_real=p;return glFinish;}
    if(!strcmp(name,"glFlush")) {flush_real=p;return glFlush;}
    if(!strcmp(name,"glDrawArrays")) {arrays_real=p;return glDrawArrays;}
    if(!strcmp(name,"glDrawElements")) {elements_real=p;return glDrawElements;}
    if(!strcmp(name,"glTexSubImage2D")) {upload_real=p;return glTexSubImage2D;}
    if(!strcmp(name,"eglSwapBuffersWithDamageEXT")) {ext_real=p;return swap_ext;}
    if(!strcmp(name,"eglSwapBuffersWithDamageKHR")) {khr_real=p;return swap_khr;}
    return p;
}
void *dlsym(void *handle,const char *name) {
    void *p=lookup(handle,name);
    if(!p) return p;
    if(!strcmp(name,"eglSwapBuffers")) {swap_real=p;return eglSwapBuffers;}
    if(!strcmp(name,"glReadPixels")) {read_real=p;return glReadPixels;}
    if(!strcmp(name,"glFinish")) {finish_real=p;return glFinish;}
    if(!strcmp(name,"glFlush")) {flush_real=p;return glFlush;}
    if(!strcmp(name,"glDrawArrays")) {arrays_real=p;return glDrawArrays;}
    if(!strcmp(name,"glDrawElements")) {elements_real=p;return glDrawElements;}
    if(!strcmp(name,"glTexSubImage2D")) {upload_real=p;return glTexSubImage2D;}
    if(!strcmp(name,"eglSwapBuffersWithDamageEXT")) {ext_real=p;return swap_ext;}
    if(!strcmp(name,"eglSwapBuffersWithDamageKHR")) {khr_real=p;return swap_khr;}
    if(!strcmp(name,"eglGetProcAddress")) return eglGetProcAddress;
    return p;
}
static int compare(const void *a,const void *b) {
    double x=*(const double *)a,y=*(const double *)b;
    return (x>y)-(x<y);
}
__attribute__((destructor)) static void report(void) {
    for(unsigned i=0;i<9;i++) {
        unsigned n=stats[i].count<CAP?stats[i].count:CAP;
        unsigned skip=n>12?12:0;
        if(!n) continue;
        unsigned count=n-skip;
        qsort(stats[i].values+skip,count,sizeof(double),compare);
        double *v=stats[i].values+skip;
        fprintf(stderr,"EGL_TIMING {\"call\":\"%s\",\"calls\":%u,\"samples\":%u,\"truncated\":%s,\"median_ms\":%.3f,\"p95_ms\":%.3f}\n",
                stats[i].name,stats[i].count,count,stats[i].count>CAP?"true":"false",
                count%2?v[count/2]:(v[count/2-1]+v[count/2])/2,v[(count*95+99)/100-1]);
    }
}
