"""J210 performance panel. All GTK work and CPU sampling run unprivileged."""
from collections import deque
import os
from pathlib import Path
import socket
import time

SYS=Path('/sys/devices/system/cpu/cpufreq')
RUNTIME=Path('/run/user')/str(os.getuid())


def cpu():
    values=[]
    for line in Path('/proc/stat').read_text().splitlines():
        if not line.startswith('cpu'):
            break
        a=list(map(int,line.split()[1:9]))
        values.append((sum(a),a[3]+a[4]))
    return values


def usage(before,after):
    return [max(0,min(100,100*(1-(idle-i)/(ticks-t)))) if ticks>t else None
            for (t,i),(ticks,idle) in zip(before,after)]


def number(path,scale=1):
    try:
        return int(path.read_text())/scale
    except (ValueError,OSError):
        return None


class Feed:
    def __init__(self):
        self.sock=None
        self.buf=b''
        self.last=0
        self.value=(None,None,None)

    def read(self):
        try:
            if not self.sock:
                self.sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
                self.sock.setblocking(False)
                self.sock.connect('/run/j210-meter.sock')
            data=self.sock.recv(4096)
            if not data:
                raise ConnectionError()
            self.buf+=data
            while b'\n' in self.buf:
                line,self.buf=self.buf.split(b'\n',1)
                busy,jobs,active=map(float,line.split())
                self.value=busy,jobs,active
                self.last=time.monotonic()
        except BlockingIOError:
            pass
        except (OSError,ValueError):
            if self.sock:
                self.sock.close()
            self.sock=None
            self.buf=b''
            self.last=0
        return self.value if time.monotonic()-self.last<3 else (None,None,None)


def fmt(n,suffix='',digits=0):
    return '—' if n is None else f'{n:.{digits}f}'+suffix


def gpu_label(sample):
    busy,jobs,active=sample
    if busy is None:
        return '等待采集'
    if busy==jobs==active==0:
        return '空闲'
    if busy<.05:
        return '短任务'
    return '有任务'


def main():
    import gi
    gi.require_version('Gtk','3.0')
    gi.require_version('PangoCairo','1.0')
    from gi.repository import Gtk,GLib,Pango,PangoCairo
    win=Gtk.Window(title='A12 性能面板')
    win.set_icon_name('utilities-system-monitor')
    win.set_default_size(648,480)
    win.move(960,130)
    area=Gtk.DrawingArea()
    area.set_size_request(486,360)
    win.add(area)
    win.connect('destroy',Gtk.main_quit)
    feed=Feed()
    history=[deque([None]*60,maxlen=60) for _ in range(2)]
    previous=cpu()
    cores=[None]*7
    gpu=(None,None,None)
    def tick():
        nonlocal previous,cores,gpu
        current=cpu()
        cores=usage(previous,current)
        previous=current
        gpu=feed.read()
        history[0].append(cores[0])
        history[1].append(gpu[0])
        area.queue_draw()
        return True

    def draw(widget,c):
        w,h=widget.get_allocated_width(),widget.get_allocated_height()
        scale=min(w/648,h/480)
        c.translate((w-648*scale)/2,(h-480*scale)/2)
        c.scale(scale,scale)
        white='edf4ff'
        muted='a3b3c9'
        mint='51e2c0'
        blue='87b6ff'
        def color(code,a=1):
            c.set_source_rgba(*(v/255 for v in bytes.fromhex(code)),a)
        def rect(x,y,width,height,code,r=12):
            if width<=0:
                return
            r=min(r,width/2,height/2)
            c.new_sub_path()
            for cx,cy,k in [(x+width-r,y+r,-1),(x+width-r,y+height-r,0),
                            (x+r,y+height-r,1),(x+r,y+r,2)]:
                c.arc(cx,cy,r,k*1.57079633,(k+1)*1.57079633)
            c.close_path()
            color(code)
            c.fill()
        def text(x,y,string,size=15,ink=white,bold=False,right=False):
            l=PangoCairo.create_layout(c)
            font=Pango.FontDescription('Sans Bold' if bold else 'Sans')
            font.set_absolute_size(size*Pango.SCALE)
            l.set_font_description(font)
            l.set_text(string,-1)
            c.move_to(x-(l.get_pixel_size()[0] if right else 0),y)
            color(ink)
            PangoCairo.show_layout(c,l)
        color('0d1422')
        c.paint()
        text(22,16,'A12   /   性能面板',22,white,True)
        text(625,22,'近 60 秒    ·    '+time.strftime('%H:%M:%S'),14,muted,right=True)
        for idx,(title,accent) in enumerate([('CPU  总占用',mint),('GPU  任务活跃',blue)]):
            x=20+idx*310
            rect(x,62,298,197,'172437')
            text(x+16,75,title,16,accent,True)
            if idx==1:
                text(x+282,75,gpu_label(gpu),15,blue,True,True)
            text(x+15,99,fmt(history[idx][-1],'%',1),37,white,True)
            for y in (157,189,221):
                rect(x+16,y,266,1,'2b394e',0)
            color(accent)
            c.set_line_width(2.4)
            for j,val in enumerate(history[idx]):
                if val is None:
                    c.new_sub_path()
                else:
                    c.line_to(x+16+j*266/59,221-val*.64)
            c.stroke()
            detail='6 核    /    Apple A12' if idx==0 else (
                'AGX    '+fmt(gpu[1],' 任务/秒')+'    ·    在途 '+fmt(gpu[2]) if gpu[0] is not None else '等待 AGX 采集服务')
            text(x+16,229,detail,14,muted)
        for i,(title,policy,ids,zone) in enumerate([('性能核',0,[0,5],1),('能效核',1,[1,2,3,4],2)]):
            x=20+i*310
            rect(x,271,298,124,'172437')
            freq=number(SYS/f'policy{policy}/scaling_cur_freq',1000)
            temp=number(Path(f'/sys/class/thermal/thermal_zone{zone}/temp'),1000)
            text(x+15,284,title,16,white,True)
            text(x+283,285,fmt(freq,' MHz')+'   '+fmt(temp,' °C',1),14,muted,right=True)
            for j,core in enumerate(ids):
                px=x+15+(j//2)*139
                y=321+(j%2)*34
                value=cores[core+1] if len(cores)>core+1 else None
                length=126 if i else 266
                text(px,y-3,'C'+str(core),13,muted)
                text(px+length,y-3,fmt(value,'%'),13,white,right=True)
                rect(px,y+17,length,5,'30425b')
                rect(px,y+17,length*(value or 0)/100,5,mint)
        mem={a.split(':')[0]:int(a.split()[1]) for a in Path('/proc/meminfo').read_text().splitlines()
             if a.startswith(('MemAvailable:','MemTotal:'))}
        text(22,408,'内存   %.2f / %.2f GiB'%((mem['MemTotal']-mem['MemAvailable'])/1048576,mem['MemTotal']/1048576),15)
        fps=RUNTIME/'j210-game.fps'
        try:
            current=float(fps.read_text()) if time.time()-fps.stat().st_mtime<3 else None
        except (OSError,ValueError):
            current=None
        text(625,407,'星轨试飞   '+fmt(current,' FPS',1),16,blue,True,True)
        text(22,445,'GPU 活跃含排队时间。普通终端可能为 0%，可用「星轨试飞」观察变化。',14,muted)
        return False

    area.connect('draw',draw)
    tick()
    GLib.timeout_add(1000,tick)
    win.show_all()
    Gtk.main()


if __name__=='__main__':
    main()
