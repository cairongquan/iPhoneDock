"""J210 user session. Limit the experimental Vulkan ICD to child processes."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

here = Path(__file__).resolve().parent


def launch(args):
    # Called by the nested desktop's panel. Avoid Wayland Zink stale buffers.
    if args == ['client']:
        for name in ('LD_LIBRARY_PATH','VK_DRIVER_FILES','MESA_LOADER_DRIVER_OVERRIDE',
                     'GALLIUM_DRIVER','LIBGL_KOPPER_DRI2','MESA_VK_WSI_DEBUG','DISPLAY'):
            os.environ.pop(name,None)
        os.environ.update(LIBGL_ALWAYS_SOFTWARE='1',GDK_BACKEND='wayland',QT_QPA_PLATFORM='wayland')
        os.execv('/usr/bin/weston-terminal',['weston-terminal'])
    if not (b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0')
            and Path('/sys/class/drm/renderD128/device/driver').resolve().name=='agx'
            and Path('/sys/module/agx/parameters/max_pstate').read_text().strip()=='4'
            and os.access('/dev/dri/renderD128',os.R_OK|os.W_OK)):
        raise SystemExit('Requires J210 full boot with AGX')
    for i,limit in enumerate([38000,65000,65000]):
        if not 0 < int(Path(f'/sys/class/thermal/thermal_zone{i}/temp').read_text()) < limit:
            raise SystemExit('Temperature outside test limits')
    for name,digest in json.loads((here/'pins.json').read_text()).items():
        if hashlib.sha256((here/name).read_bytes()).hexdigest()!=digest:
            raise SystemExit('GPU input mismatch')
    env = os.environ.copy()
    for name in ('LIBGL_ALWAYS_SOFTWARE','LIBGL_KOPPER_DISABLE','WAYLAND_DISPLAY','VK_ICD_FILENAMES'):
        env.pop(name,None)
    env.update(VK_DRIVER_FILES=str(here/'icd.json'),LD_LIBRARY_PATH=str(here),
               MESA_LOADER_DRIVER_OVERRIDE='zink',GALLIUM_DRIVER='zink',
               LIBGL_KOPPER_DRI2='true',MESA_VK_WSI_DEBUG='sw',MESA_SHADER_CACHE_DISABLE='true')
    if args==['desktop']:
        def stop(signum, frame):
            raise SystemExit(128+signum)
        signal.signal(signal.SIGTERM,stop)
        sock = 'j210-'+str(os.getpid())
        runtime = Path(env['XDG_RUNTIME_DIR'])
        log = runtime/(sock+'.log')
        with subprocess.Popen(['weston','--backend=x11-backend.so','--renderer=gl',
                               '--width=1024','--height=768','--socket='+sock,'--idle-time=0',
                               '--config='+str(here/'weston.ini'),'--log='+str(log)],env=env) as proc:
            try:
                for _ in range(100):
                    if proc.poll() is not None:
                        raise SystemExit('Weston exited')
                    if (runtime/sock).is_socket() and log.exists() and 'GL renderer: zink Vulkan 1.3(Apple A12' in log.read_text():
                        break
                    time.sleep(.1)
                else:
                    raise SystemExit('A12 compositor unavailable')
                subprocess.Popen([sys.executable,'-B',__file__,'client'], env=dict(env,WAYLAND_DISPLAY=sock))
                return proc.wait()
            finally:
                if proc.poll() is None:
                    proc.terminate()
                log.unlink(missing_ok=True)
    env.update(GDK_BACKEND='x11', QT_QPA_PLATFORM='xcb')
    if args==['apps']:
        cmd = ['xfce4-appfinder','--disable-server']
    elif args[:1]==['run'] and args[1:]:
        cmd = args[1:]
    else:
        raise SystemExit('usage: gpu-session.py apps | desktop | run PROGRAM [args]')
    os.execvpe(cmd[0],cmd,env)


if __name__=='__main__':
    sys.exit(launch(sys.argv[1:]))
