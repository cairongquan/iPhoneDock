"""Offline J210 evidence from the local, untracked Mac build cache. Run at repo root."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess


def audit():
    parser = runpy.run_path('tools/peripherals/j210-board.py')
    nodes = parser['load'](Path.home()/'Library/Caches/orchard/files'/('sha256-'+parser['PIN']))
    result = {'hashes': {'adt':parser['PIN']}, 'adt':{}, 'boot_gfx':{}}

    def local(name):
        p = Path('build')/name
        data = p.read_bytes()
        result['hashes'][name] = hashlib.sha256(data).hexdigest()
        return data

    for key in ('sgx','gfx-asc','avd'):
        n = nodes[key]
        result['adt'][key] = dict(compatible=n['compatible'].rstrip(b'\0').decode(),
            interrupts=[i for i, in struct.iter_unpack('<I', n['interrupts'])],
            relative_windows=[[hex(a),hex(b)] for a,b in struct.iter_unpack('<QQ', n['reg'])])
    avd = nodes['avd']
    result['adt']['avd'].update(version=parser['word'](avd['avd-version']),
        mapper=[k for k,v in nodes.items() if v.get('AAPL,phandle') == avd['iommu-parent']])
    for board in ('j210','n841','j171a'):
        manifest = json.loads(local('touch/data/devices/'+board+'/boot.json'))
        result['boot_gfx'][board] = [
            [g['ipsw']['restore']['build'], g['sha256'], 'GFX' in f['loaded_by_iboot']]
            for f in manifest['firmware'] if (g := f['inputs'].get('GFX'))]
    env = dict(os.environ, DYLD_LIBRARY_PATH=str(Path('build/t03/dtc-1.7.2/libfdt').resolve()))
    tree = subprocess.run(['build/t03/bin/dtc','-q','-I','dtb','-O','dts'], env=env,
                          input=local('touch/j210-wifi-power.dtb'), check=True, capture_output=True).stdout.decode()
    result['dt'] = {}
    for key in ('gpu@206400000','mbox@206408000'):
        node = re.search(r'\n\t\t'+key+r' \{(.*?)\n\t\t\};',tree,re.S)
        status = re.search(r'\n\t\t\tstatus = "(.*?)";',node[1]) if node else None
        result['dt'][key] = status[1] if status else ('implicit' if node else 'absent')
    result['dt']['avd'] = bool(re.search(r'\bavd@|apple,t\d+-avd"',tree))
    cfg = local('j210-protocol/config').decode()
    result['config'] = re.findall(r'^CONFIG_(?:ARM_APPLE_SOC_CPUFREQ|DRM_AGX|VIDEO_APPLE_AVD2)=.$',cfg,re.M)
    drv = local('av-audit/avd-drv.c').decode()
    result['avd2'] = dict(matches=re.findall(r'\.compatible\s*=\s*"(apple,t802\d-avd)"',drv),
                          resources=re.findall(r'ioremap_resource_byname\(pdev, "(\w+)"',drv),
                          requests='supports_requests = true' in drv)
    agx = local('av-audit/drivers/gpu/drm/agx/agx_drv.c').decode()
    result['agx'] = re.findall(r'\{ "(\w+)", "(RTKit-[^"]+)"',agx)
    return result


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
