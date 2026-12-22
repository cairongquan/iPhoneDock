"""Measure cached Wayland layer motion on Weston. Never use the login display."""
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess as sp
import tempfile
import time


def analyze(text):
    rows=text.splitlines()
    m=re.fullmatch(r'presented=(\d+) discarded=(\d+) hardware=(\d+)',rows[-1] if rows else '')
    if not m:
        raise ValueError('missing presentation summary')
    shown,discarded,hw=map(int,m.groups())
    if shown+discarded!=132 or shown!=len(rows) or hw>shown or shown<=12:
        raise ValueError('incomplete sample')
    intervals=[int(v)/1e6 for v in rows[:-1]]
    if min(intervals)<=0:
        raise ValueError('nonmonotonic')
    sample=intervals[11:]  # 12 warmup presentations including the first timestamp.
    return dict(intervals=len(sample),presented=shown,discarded=discarded,hw_completion=hw,
                median_ms=round(statistics.median(sample),3),
                p95_ms=round(sorted(sample)[math.ceil(.95*len(sample))-1],3),
                above_25ms=sum(v>25 for v in sample))


def measure(folder,backend,engine,window):
    for n,limit in enumerate([38000,65000,65000]):
        if not 0<int(Path(f'/sys/class/thermal/thermal_zone{n}/temp').read_text())<limit:
            raise RuntimeError('temperature')
    socket='j210-motion-'+str(os.getpid())
    env=dict(os.environ,XDG_RUNTIME_DIR=str(folder))
    env.pop('WAYLAND_DISPLAY',None)
    timing=os.getenv('J210_EGL_TIMING')
    if timing and engine=='gl':
        if not Path(timing).is_absolute() or not Path(timing).is_file():
            raise ValueError('timing library must exist and be absolute')
        env['LD_PRELOAD']=timing
    trace=os.getenv('J210_TIMELINE_DIR')
    if trace and (not Path(trace).is_absolute() or not Path(trace).is_dir()):
        raise ValueError('timeline directory must exist and be absolute')
    ini=folder/'motion.ini'
    ini.write_text(f'[core]\nrepaint-window={window}\n[shell]\nanimation=zoom\nclose-animation=fade\n')
    log=folder/'weston.log'
    gpu=Path.home()/'.local/share/j210-gpu/gpu-session.py'
    cmd=['python3','-B',str(gpu),'run'] if engine=='gl' else []
    cmd+=['weston','--socket='+socket,'--config='+str(ini),'--log='+str(log),
          '--backend='+backend,'--renderer='+engine,'--width=2048','--height=1536','--idle-time=0']
    if trace:
        cmd+=['--debug']
    reader=None
    with sp.Popen(cmd,env=env,stdout=sp.DEVNULL) as server:
        try:
            for _ in range(50):
                if server.poll() is not None:
                    raise RuntimeError('Weston stopped: '+(log.read_text()[-3000:] if log.exists() else 'no log'))
                if (folder/socket).is_socket() and log.exists() and 'desktop-shell.so' in log.read_text():
                    break
                time.sleep(.1)
            else:
                raise RuntimeError('no socket')
            data=log.read_text()
            if f'Output repaint window is {window} ms' not in data:
                raise RuntimeError('repaint setting')
            if engine=='gl' and ('GL renderer: zink Vulkan 1.3(Apple A12' not in data or
                    not any(f.resolve()==Path('/dev/dri/renderD128') for f in Path(f'/proc/{server.pid}/fd').glob('*'))):
                raise RuntimeError('renderer')
            if trace:
                destination=Path(trace)/f'{backend}-{engine}-{window}.json'
                reader=sp.Popen(['weston-debug','-o',str(destination),'timeline'],
                                env=dict(env,WAYLAND_DISPLAY=socket),stdout=sp.DEVNULL)
                time.sleep(.2)
                if reader.poll() is not None:
                    raise RuntimeError('timeline reader stopped')
            time.sleep(.75)
            output=sp.check_output(['./slide'],env=dict(env,WAYLAND_DISPLAY=socket),timeout=15,text=True)
            return dict(backend=backend,renderer=engine,repaint_ms=window,**analyze(output))
        finally:
            if reader is not None:
                reader.terminate()
                try:
                    reader.wait(3)
                except sp.TimeoutExpired:
                    reader.kill()
                    reader.wait()
            server.terminate()
            try:
                server.wait(3)
            except sp.TimeoutExpired:
                server.kill()
                server.wait()


if __name__=='__main__':
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise SystemExit('requires J210')
    if not re.fullmatch(r':[1-9]\d{1,2}',os.getenv('DISPLAY','')) or os.getenv('J210_VIRTUAL')!='1':
        raise SystemExit('requires isolated Xvfb')
    for mode in ('headless','x11'):
        for engine,ms in [('gl',7),('gl',16),('pixman',16)]:
            with tempfile.TemporaryDirectory(dir=os.environ['XDG_RUNTIME_DIR']) as tmp:
                print(json.dumps(measure(Path(tmp),mode,engine,ms)),flush=True)
