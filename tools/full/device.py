"""Unprivileged checks on J210. Never submit a second hardware job."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import bench


def cool():
    t = bench.sample()['milli_c']
    return all(0 < (t.get('thermal_zone'+str(i)) or 0) < limit
               for i, limit in enumerate([38000, 65000, 65000]))


def cpu():
    policies = sorted(Path('/sys/devices/system/cpu/cpufreq').glob('policy*'))
    def ticks():
        return [dict(map(int, line.split()) for line in (p/'stats/time_in_state').read_text().splitlines())
                for p in policies]
    limits = [bench.number(p/'scaling_max_freq') for p in policies]
    if limits != [2376000, 1572000] or not cool() or len(os.sched_getaffinity(0)) != 6:
        return False
    before = ticks()
    result = bench.cpu(2, 6)
    delta = [b[f]-a[f] for a,b,f in zip(before,ticks(),limits)]
    print('CPU', result, 'kHz', limits, 'max ticks', delta, 'm°C', bench.sample()['milli_c'])
    return min(delta)>0 and cool()


def inventory():
    info = bench.inventory()
    if not info['j210'] or info['kernel'] != '7.3.0-rc1-orchard-apple-16k':
        raise SystemExit('unexpected board/kernel')
    bt = Path('/sys/bus/pci/devices/0000:01:00.1/of_node')
    cards = list(Path('/sys/class/sound').glob('card[0-9]*'))
    print('Bluetooth board', bench.read(bt/'brcm,board-type') or 'missing',
          'BCAL', (bt/'brcm,taurus-cal-blob').exists(),
          'HCI', len(list(Path('/sys/class/bluetooth').glob('hci*'))))
    print('ALSA cards', len(cards), 'playback',len(list(Path('/dev/snd').glob('pcm*p'))),
          'MCA DMA', any(bench.DT.glob('soc/mca@*/dmas')))
    print('Video',info['video'],'media', info['media_nodes'])
    print('AGX',info['render'],'pstate cap',bench.read(Path('/sys/module/agx/parameters/max_pstate')))
    print('CPU peak', 'PASS' if cpu() else 'unconfirmed')


def draw(mode):
    env = dict(os.environ, MESA_SHADER_CACHE_DISABLE='true')
    if mode == 'agx':
        info = bench.inventory()
        if not (cool() and info['j210']
                and 'Option "AccelMethod" "none"' in bench.read(Path('/etc/X11/xorg.conf.d/90-j210-software.conf')) and info['render']=={'renderD128':'agx'}
                and bench.read(Path('/sys/module/agx/parameters/max_pstate'))=='4'
                and bench.read(bench.DT/'aliases/bluetooth0')=='/soc/pcie@610000000/pci@2,0/bluetooth@0,1'):
            raise SystemExit('AGX preconditions failed')
        Path('icd.json').write_text(json.dumps({'file_format_version':'1.0.0','ICD':{
            'library_path':str(Path.cwd()/'libvulkan_asahi.so'),'api_version':'1.4.366'}}))
        env.update(LD_LIBRARY_PATH=str(Path.cwd()), VK_DRIVER_FILES=str(Path.cwd()/'icd.json'))
    else:
        env['VK_DRIVER_FILES']='/usr/share/vulkan/icd.d/lvp_icd.json'
    Path('frame.rgba').unlink(missing_ok=True)
    subprocess.run(['./frame',mode],env=env,check=True,timeout=18)
    import present
    data = Path('frame.rgba').read_bytes()
    for window in (False,True):
        report = present.display_frame(data,640,384,window,{})
        print(mode, report)
        if 'error' in report:
            raise SystemExit(1)


if __name__ == '__main__':
    if sys.argv[1:] == ['inventory']:
        inventory()
    elif sys.argv[1:] in (['cpu'],['agx']):
        draw(sys.argv[1])
    else:
        raise SystemExit(2)
