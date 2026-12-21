"""Check the actual XFCE launcher's environment, never print its contents."""
import os
from pathlib import Path
import subprocess
import time


def panel_env():
    keys={'DISPLAY','XAUTHORITY','XDG_RUNTIME_DIR','LD_LIBRARY_PATH','GALLIUM_DRIVER',
          'VK_DRIVER_FILES','VK_ICD_FILENAMES','MESA_LOADER_DRIVER_OVERRIDE',
          'LIBGL_KOPPER_DRI2','LIBGL_KOPPER_DISABLE','LIBGL_ALWAYS_SOFTWARE',
          'MESA_VK_WSI_DEBUG','MESA_SHADER_CACHE_DISABLE'}
    for p in Path('/proc').glob('[0-9]*'):
        try:
            if p.stat().st_uid!=os.getuid() or (p/'comm').read_text().strip()!='xfce4-panel':
                continue
            env={}
            for item in (p/'environ').read_bytes().split(b'\0'):
                k,_,v=item.partition(b'=')
                if os.fsdecode(k) in keys:
                    env[os.fsdecode(k)]=os.fsdecode(v)
            if env.get('DISPLAY') in (':0',':0.0'):
                return env
        except OSError:
            continue
    return {}


def wait_panel():
    # LightDM can expose a working X server before xfce4-panel exists.
    for i in range(31):
        env=panel_env()
        if env:
            return env
        if i<30:
            time.sleep(.5)
    return {}


def check():
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        return 'wrong-target'
    if 'j210.gpu_apps=1' not in Path('/proc/cmdline').read_text().split():
        return 'baseline'
    env=wait_panel()
    if not env:
        return 'no-panel'
    if env.get('GALLIUM_DRIVER')!='zink':
        return 'fallback'
    for i,limit in enumerate((38000,65000,65000)):
        if not 0<int(Path(f'/sys/class/thermal/thermal_zone{i}/temp').read_text())<limit:
            return 'temperature'
    p=subprocess.run(['/usr/bin/glxinfo','-B'],timeout=7,env=dict(env,HOME=str(Path.home()),
                     PATH='/usr/bin:/bin',LC_ALL='C'),capture_output=True)
    if not p.returncode and b'Accelerated: yes' in p.stdout and b'OpenGL renderer string: zink Vulkan 1.3(Apple A12 (G11P 11)' in p.stdout:
        return 'A12'
    if b'VK_ERROR_INCOMPATIBLE_DRIVER' in p.stderr or b'failed to load driver: zink' in p.stderr:
        return 'zink-load-failed'
    return 'renderer-failed'


if __name__=='__main__':
    print(check())
