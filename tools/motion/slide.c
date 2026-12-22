/* Private Weston test. One immutable background and two independent layers.
 * All animation frames change only subsurface positions, never pixel buffers. */
#define _GNU_SOURCE
#include <wayland-client.h>
#include "xdg.h"
#include "feedback.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include <math.h>

static struct wl_compositor *comp;
static struct wl_subcompositor *sub;
static struct wl_shm *shm;
static struct xdg_wm_base *shell;
static struct wp_presentation *present;
static struct wl_surface *root;
static struct wl_subsurface *card,*shade;
static int ready, sent, done, skipped, hw;
static uint64_t last;

static void global(void *d,struct wl_registry *reg,uint32_t id,const char *name,uint32_t version) {
#define GET(p,t) if (!strcmp(name,t##_interface.name)) p=wl_registry_bind(reg,id,&t##_interface,1)
    GET(comp,wl_compositor);
    GET(sub,wl_subcompositor);
    GET(shm,wl_shm);
    GET(shell,xdg_wm_base);
    GET(present,wp_presentation);
}
static void removed(void *d,struct wl_registry *r,uint32_t id){}
static void ping(void *d,struct xdg_wm_base *s,uint32_t id){xdg_wm_base_pong(s,id);}
static void configured(void *d,struct xdg_surface *s,uint32_t serial){
    xdg_surface_ack_configure(s,serial);
    ready=1;
}
static void size(void *d,struct xdg_toplevel *t,int32_t w,int32_t h,struct wl_array *state){}
static void close_window(void *d,struct xdg_toplevel *t){exit(2);}
static void clock_id(void *d,struct wp_presentation *p,uint32_t id){}
static void output(void *d,struct wp_presentation_feedback *f,struct wl_output *o){}
static void shown(void *d,struct wp_presentation_feedback *f,uint32_t hi,uint32_t lo,uint32_t ns,
                  uint32_t refresh,uint32_t a,uint32_t b,uint32_t flags) {
    uint64_t now=(((uint64_t)hi<<32)|lo)*1000000000ULL+ns;
    if (last && now<=last) exit(3);
    if (last) printf("%llu\n",(unsigned long long)(now-last));
    if (flags & WP_PRESENTATION_FEEDBACK_KIND_HW_COMPLETION) hw++;
    last=now;
    done++;
    wp_presentation_feedback_destroy(f);
}
static void discard(void *d,struct wp_presentation_feedback *f){
    skipped++;
    wp_presentation_feedback_destroy(f);
}
static const struct wp_presentation_feedback_listener timing={output,shown,discard};
static struct wl_buffer *pixels(int w,int h,uint32_t color,int panel){
    int n=w*h*4;
    int fd=memfd_create("j210-panel",MFD_CLOEXEC);
    if(fd<0 || ftruncate(fd,n)) exit(4);
    uint32_t *p=mmap(NULL,n,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    if(p==MAP_FAILED) exit(4);
    for(int y=0;y<h;y++) for(int x=0;x<w;x++){
        int edge=panel && (x<18 || x>=w-18) && (y<18 || y>=h-18);
        int u=x<18?17-x:x-w+18, v=y<18?17-y:y-h+18;
        uint32_t fill=color;
        if(panel==1 && y>55 && y%56<7 && x>28 && x<w-48) fill=0xffb5c5da;
        p[y*w+x]=edge && u*u+v*v>324?0:fill;
    }
    struct wl_shm_pool *pool=wl_shm_create_pool(shm,fd,n);
    struct wl_buffer *buf=wl_shm_pool_create_buffer(pool,0,w,h,w*4,WL_SHM_FORMAT_ARGB8888);
    wl_shm_pool_destroy(pool);
    munmap(p,n);
    close(fd);
    return buf;
}
static void attach(struct wl_surface *s,int w,int h,uint32_t color,int panel){
    wl_surface_attach(s,pixels(w,h,color,panel),0,0);
    wl_surface_damage(s,0,0,w,h);
}
static struct wl_subsurface *layer(uint32_t color,int panel){
    struct wl_surface *s=wl_compositor_create_surface(comp);
    struct wl_subsurface *layer=wl_subcompositor_get_subsurface(sub,s,root);
    attach(s,420,260,color,panel);
    wl_surface_commit(s);
    return layer;
}
static void next(void *data,struct wl_callback *cb,uint32_t timestamp);
static const struct wl_callback_listener frame={next};
static void next(void *data,struct wl_callback *cb,uint32_t timestamp){
    if(cb) wl_callback_destroy(cb);
    double t=(sent%60)/59.;
    double phase=sent/60%2 ? 1-t*t*(3-2*t) : t;
    int x=90+lround(860*phase), y=210+lround(72*sin(phase*M_PI));
    wl_subsurface_set_position(card,x,y);
    wl_subsurface_set_position(shade,x,y+10);
    wp_presentation_feedback_add_listener(wp_presentation_feedback(present,root),&timing,NULL);
    if(++sent<132) wl_callback_add_listener(wl_surface_frame(root),&frame,NULL);
    wl_surface_commit(root);
}
int main(void){
    const char *socket=getenv("WAYLAND_DISPLAY");
    if(!socket || strncmp(socket,"j210-motion-",12)) return 1;
    struct wl_display *display=wl_display_connect(NULL);
    if(!display) return 1;
    struct wl_registry *reg=wl_display_get_registry(display);
    const struct wl_registry_listener events={global,removed};
    wl_registry_add_listener(reg,&events,NULL);
    if(wl_display_roundtrip(display)<0 || !shell || !comp || !sub || !shm || !present) return 1;
    const struct xdg_wm_base_listener pong={ping};
    const struct wp_presentation_listener clock={clock_id};
    xdg_wm_base_add_listener(shell,&pong,NULL);
    wp_presentation_add_listener(present,&clock,NULL);
    root=wl_compositor_create_surface(comp);
    struct xdg_surface *x=xdg_wm_base_get_xdg_surface(shell,root);
    const struct xdg_surface_listener cfg={configured};
    xdg_surface_add_listener(x,&cfg,NULL);
    struct xdg_toplevel *top=xdg_surface_get_toplevel(x);
    const struct xdg_toplevel_listener top_events={.configure=size,.close=close_window};
    xdg_toplevel_add_listener(top,&top_events,NULL);
    xdg_toplevel_set_title(top,"J210 motion");
    wl_surface_commit(root);
    while(!ready) if(wl_display_dispatch(display)<0) return 2;
    attach(root,1440,860,0xff182740,0);
    shade=layer(0x61000000,2);
    card=layer(0xffedf3ff,1);
    next(NULL,NULL,0);
    while(done+skipped<132) if(wl_display_dispatch(display)<0) return 2;
    printf("presented=%d discarded=%d hardware=%d\n",done,skipped,hw);
    wl_display_disconnect(display);
    return 0;
}
