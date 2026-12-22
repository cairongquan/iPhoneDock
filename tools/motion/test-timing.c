/* Compile twice, as a fake API library and as its consumer. No GPU needed. */
#include <stddef.h>
#include <string.h>
#include <assert.h>
#ifdef FAKE_LIBRARY
static int count;
int stub_count(void){return count;}
int eglSwapBuffers(void *d,void *s){assert(d==(void *)1 && s==(void *)2);count++;return 7;}
void glReadPixels(int x,int y,int w,int h,unsigned format,unsigned type,void *data){
    assert(x==1 && y==2 && w==3 && h==4 && format==5 && type==6);*(int *)data=33;count++;
}
void glFinish(void){count++;}
void glFlush(void){count++;}
void glDrawArrays(unsigned mode,int first,int n){assert(mode==1 && first==2 && n==3);count++;}
void glDrawElements(unsigned mode,int n,unsigned type,const void *p){assert(mode==1 && n==2 && type==3 && p==(void *)4);count++;}
void glTexSubImage2D(unsigned t,int l,int x,int y,int w,int h,unsigned f,unsigned type,const void *p){
    assert(t==1 && l==2 && x==3 && y==4 && w==5 && h==6 && f==7 && type==8 && p==(void *)9);count++;
}
static int ext(void *d,void *s,const int *r,int n){assert(d==(void *)1 && s==(void *)2 && r[0]==3 && n==1);count++;return 9;}
static int khr(void *d,void *s,const int *r,int n){assert(d==(void *)1 && s==(void *)2 && r[0]==3 && n==1);count++;return 10;}
void *eglGetProcAddress(const char *name){
    if(!strcmp(name,"eglSwapBuffersWithDamageEXT"))return ext;
    if(!strcmp(name,"eglSwapBuffersWithDamageKHR"))return khr;
    if(!strcmp(name,"glDrawElements"))return glDrawElements;
    return NULL;
}
#else
extern int stub_count(void);
extern int eglSwapBuffers(void *,void *);
extern void glReadPixels(int,int,int,int,unsigned,unsigned,void *);
extern void glFinish(void);
extern void glFlush(void);
extern void glDrawArrays(unsigned,int,int);
extern void glDrawElements(unsigned,int,unsigned,const void *);
extern void glTexSubImage2D(unsigned,int,int,int,int,int,unsigned,unsigned,const void *);
extern void *eglGetProcAddress(const char *);
int main(void){
    int data=0,rect=3;
    assert(eglSwapBuffers((void *)1,(void *)2)==7);
    glReadPixels(1,2,3,4,5,6,&data);assert(data==33);
    glFinish();glFlush();glDrawArrays(1,2,3);glDrawElements(1,2,3,(void *)4);
    glTexSubImage2D(1,2,3,4,5,6,7,8,(void *)9);
    int (*swap)(void *,void *,const int *,int)=eglGetProcAddress("eglSwapBuffersWithDamageEXT");
    assert(swap && swap((void *)1,(void *)2,&rect,1)==9);
    swap=eglGetProcAddress("eglSwapBuffersWithDamageKHR");
    assert(swap && swap((void *)1,(void *)2,&rect,1)==10);
    void (*draw)(unsigned,int,unsigned,const void *)=eglGetProcAddress("glDrawElements");
    assert(draw);draw(1,2,3,(void *)4);
    assert(!eglGetProcAddress("not_supported"));
    assert(stub_count()==10);
    return 0;
}
#endif
