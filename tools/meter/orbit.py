"""Original SDL2/OpenGL gate dodger. Drag the ship or use arrow keys."""
import ctypes as c
import math
import os
from pathlib import Path
import random
import statistics
import sys
import time


def run(demo):
    s=c.CDLL('libSDL2-2.0.so.0')
    i,p,b,f=c.c_int,c.c_void_p,c.c_char_p,c.c_float
    def bind(name,result,*args):
        fn=getattr(s,'SDL_'+name)
        fn.argtypes=args
        fn.restype=result
        return fn
    error=bind('GetError',b)
    if bind('Init',i,i)(32):
        raise RuntimeError(error())
    bind('SetHint',i,b,b)(b'SDL_RENDER_DRIVER',b'opengl')
    win=bind('CreateWindow',p,b,i,i,i,i,i)(b'Starline',70,130,800,600,4)
    renderer=bind('CreateRenderer',p,p,i,i)(win,-1,2)
    if not win or not renderer:
        raise RuntimeError(error())
    gl=c.CDLL('libGL.so.1')
    gl.glGetString.restype=b
    name=gl.glGetString(0x1F01).decode()
    if 'Apple A12' not in name or 'zink' not in name or not any(
            a.resolve()==Path('/dev/dri/renderD128') for a in Path('/proc/self/fd').glob('*')):
        raise RuntimeError('AGX unavailable')
    print(name,flush=True)
    title=bind('SetWindowTitle',None,p,b)
    poll=bind('PollEvent',i,p)
    keys=bind('GetKeyboardState',c.POINTER(c.c_ubyte),p)(None)
    mouse=bind('GetMouseState',i,p,p)
    clear=bind('RenderClear',i,p)
    bind('SetRenderDrawColor',i,p,i,i,i,i)(renderer,8,13,35,255)
    present=bind('RenderPresent',None,p)
    geometry=bind('RenderGeometry',i,p,p,p,i,p,i)
    class Vertex(c.Structure):
        _fields_=[('x',f),('y',f),('rgba',c.c_uint32),('u',f),('v',f)]
    data=(Vertex*4096)()
    def rgb(color):
        return int.from_bytes(bytes.fromhex(color+'ff'),'little')
    cyan,ice,coral,gold,dim,sky,violet,ink=map(rgb,
        ['47ebdb','edfaff','ff6081','ffce70','25335a','668aff','ad82ff','111c41'])
    def tri(a,b,d,tint):
        nonlocal n
        for x,y in (a,b,d):
            v=data[n]
            v.x,v.y,v.rgba=x,y,tint
            n+=1
    def box(x,y,w,h,tint):
        tri((x,y),(x+w,y),(x,y+h),tint)
        tri((x+w,y),(x+w,y+h),(x,y+h),tint)
    rng=random.Random(210)
    stars=[(rng.randrange(800),rng.randrange(600),rng.choice([1,1,2,3])) for _ in range(100)]
    gates=[[rng.randrange(140,660),-220*j,False] for j in range(4)]
    event=(i*16)()
    x=i()
    ship=target=400
    score=miss=frames=n=0
    stamp=Path('/run/user')/str(os.getuid())/'j210-game.fps'
    start=last=base=time.monotonic()
    rates=[]
    costs=[]
    while True:
        now=time.monotonic()
        dt=min(.05,now-last)
        last=now
        while poll(event):
            if event[0]==256 or (event[0]==512 and event[3]&255==14):
                return
        if keys[41] or (demo and now-start>=30):
            break
        if demo:
            target=min((g for g in gates if g[1]<525),key=lambda g:525-g[1])[0]
        elif mouse(c.byref(x),None)&1:
            target=x.value
        elif keys[79] or keys[80]:
            target+=dt*560*(keys[79]-keys[80])
        target=max(22,min(778,target))
        ship+=(target-ship)*min(1,dt*12)
        n=0
        clear(renderer)
        for sx,sy,size in stars:
            box(sx,(sy+(now-start)*size*56)%600,size,size*2,dim if size==1 else sky)
        for j in range(9):
            a=400+(j-4)*32
            tri((a,0),(400+(j-4)*180,600),(402+(j-4)*180,600),ink)
        for g in gates:
            g[1]+=dt*min(320,195+score*3)
            center,y,passed=g
            if not passed and y>=510:
                g[2]=True
                if abs(center-ship)<84:
                    score+=1
                else:
                    miss+=1
            if y>620:
                g[:]=[rng.randrange(140,660),y-880,False]
            for left,w in ((0,center-105),(center+105,695-center)):
                box(left,y,w,14,dim)
                box(left,y,w,3,coral)
            for side in (-1,1):
                a=center+side*105
                box(a-4,y-5,8,24,gold)
                tri((a,y+7),(a+side*32,y-8),(a+side*32,y+22),coral)
        tri((ship-10,528),(ship,548+math.sin(now*28)*9),(ship+10,528),gold)
        tri((ship,483),(ship-26,537),(ship+26,537),sky)
        tri((ship,483),(ship-9,532),(ship+9,532),ice)
        tri((ship,506),(ship-6,522),(ship+6,522),violet)
        for j in range(score%41):
            box(16+9*j,16,6,14,cyan)
        for j in range(min(40,miss)):
            box(776-9*j,16,6,14,coral)
        if geometry(renderer,None,data,n,None,0):
            raise RuntimeError(error())
        present(renderer)
        frames+=1
        if now-base>=1:
            fps=frames/(now-base)
            if rates and demo:
                costs.append(fps)
            rates.append(fps)
            text=f'星轨试飞    {fps:.1f} FPS    穿越 {score}    碰撞 {miss}    '+('自动演示' if demo else '拖动或方向键移动')
            title(win,text.encode())
            with stamp.open('w') as out:
                out.write(f'{fps:.1f}')
            if demo:
                print(text,flush=True)
            for zone,limit in enumerate((38000,65000,65000)):
                if not 0<int(Path(f'/sys/class/thermal/thermal_zone{zone}/temp').read_text())<limit:
                    raise RuntimeError('temperature')
            frames=0
            base=now
        time.sleep(max(0,1/60-(time.monotonic()-now)))
    if costs:
        print('mean/min/max',statistics.mean(costs),min(costs),max(costs))


if __name__=='__main__':
    try:
        run(sys.argv[1:]==['--demo'])
    finally:
        c.CDLL('libSDL2-2.0.so.0').SDL_Quit()
