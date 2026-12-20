"""Read only DRM scheduling events in a private trace instance. Output aggregates only."""
import os
from pathlib import Path
import re
import select
import signal
import time

EVENT=re.compile(rb'(\d+\.\d+): drm_sched_job_(run|done): (?:dev=206400000\.gpu, )?fence=(\d+:\d+)(?:, ring=agx,| signaled)')


class Activity:
    def __init__(self,start):
        self.active=set()
        self.start=self.last=start
        self.busy=self.jobs=0

    def advance(self,t):
        t=max(t,self.last)
        if self.active:
            self.busy+=t-self.last
        self.last=t

    def event(self,t,kind,key):
        self.advance(t)
        if kind==b'run':
            self.active.add(key)
            self.jobs+=1
        else:
            self.active.discard(key)

    def sample(self,end):
        self.advance(end)
        duration=self.last-self.start
        result=(100*self.busy/duration,self.jobs/duration,len(self.active))
        self.start=self.last
        self.jobs=self.busy=0
        return result


def collect():
    d=Path('/sys/kernel/tracing/instances')/('j210-meter-'+str(os.getpid()))
    d.mkdir()
    try:
        (d/'trace_clock').write_text('mono')
        (d/'buffer_size_kb').write_text('256')
        for event in ('done','run'):
            (d/'events/gpu_scheduler'/('drm_sched_job_'+event)/'enable').write_text('1')
        fd=os.open(d/'trace_pipe',os.O_RDONLY|os.O_NONBLOCK)
        try:
            meter=Activity(time.monotonic())
            while True:
                remaining=meter.start+1-time.monotonic()
                if remaining>0 and select.select([fd],[],[],remaining)[0]:
                    data=os.read(fd,65536)
                    if b'LOST ' in data:
                        raise RuntimeError('trace overflow')
                    for m in EVENT.finditer(data):
                        meter.event(float(m[1]),m[2],m[3])
                    continue
                busy,jobs,queued=meter.sample(time.monotonic())
                os.write(1,f'{busy:.2f} {jobs:.1f} {queued}\n'.encode())
        finally:
            os.close(fd)
    finally:
        d.rmdir()


if __name__=='__main__':
    def stop(*_):
        raise SystemExit
    signal.signal(signal.SIGTERM,stop)
    try:
        collect()
    except (BrokenPipeError,ConnectionResetError):
        pass
