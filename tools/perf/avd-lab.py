"""J210 AVD resource rehearsal. No bootable output or device access."""
from hashlib import sha256
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
os.chdir(root)
tools = root/'build/t03/dtc-1.7.2'
os.environ['DYLD_LIBRARY_PATH'] = str(tools/'libfdt')
os.environ['PATH'] = f"{root}/build/t03/bin:{tools}:" + os.environ['PATH']


def require(ok, label):
    if not ok:
        raise ValueError(label)


def pinned(file, digest):
    data = Path(file).read_bytes()
    require(sha256(data).hexdigest() == digest, file)
    return data


def call(*args):
    return subprocess.check_output(args, text=True).strip()


def audit():
    base = 'build/touch/j210-wifi-power.dtb'
    pinned(base, '8d9fff09b603d246d3ae3eef21efd5a92b002c0d9cf48df708d46c1c7d4d8646')
    src = pinned('build/agx-1220/t8027.dtsi',
                 '8b359d0531f2e1bc8a67624a374d26c95e2e5fd70b0ecf67868afffdf205467c').decode()
    board = runpy.run_path('tools/peripherals/j210-board.py')
    nodes = board['load'](Path.home()/'Library/Caches/orchard/files'/('sha256-'+board['PIN']))
    avd, dart, mapper = [nodes[k] for k in ('avd','dart-avd','dart-avd/mapper-avd')]
    require(avd['compatible'] == b'avd,t8020\0' and board['word'](avd['avd-version']) == 2, 'AVD')
    require(avd['iommu-parent'] == mapper['AAPL,phandle'] and mapper['reg'] == bytes(4), 'stream')
    require(struct.unpack('<QQ', avd['reg']) == (0x68000000, 0x2000000), 'AVD range')
    require(struct.unpack('<QQ', dart['reg']) == (0x69010000, 0x4000), 'DART range')
    require(struct.unpack('<III', avd['interrupts'] + dart['interrupts']) == (317,318,324), 'IRQs')
    require(board['word'](dart['page-size']) == 16384, 'DART page')
    region = src.split('video-codec@269070000 {')[1].split('};')[0]
    windows = [(int(a,16),int(b,16)) for a,b in re.findall(
        r'<0x2 (0x[0-9a-f]+) 0x0 (0x[0-9a-f]+)>',region)]
    names = re.findall(r'"(\w+)"', region.split('reg-names =')[1].split(';')[0])
    require(names == ['piodma','code','sram','mbox','ctrl'] and len(windows)==5, 'window names')
    end = 0x69014000
    for addr, length in windows:
        require(end <= addr < addr+length <= 0x6a000000, 'overlap or outside ADT range')
        end = addr+length
    cells = [v for addr,size in windows for v in (2,addr,0,size)]
    reg = ' '.join(map(str,cells))
    labels = ', '.join('"'+n+'"' for n in names)
    # No compatible strings. Even an accidental status edit cannot bind a driver.
    overlay = f'''/dts-v1/;
/plugin/;
&{{/soc}} {{
    #address-cells = <2>;
    #size-cells = <2>;
    lab_dart: iommu@269010000 {{
        status = "disabled";
        #iommu-cells = <1>;
        reg = <2 0x69010000 0 0x4000>;
        interrupt-parent = <&aic>;
        interrupts = <0 324 4>;
        power-domains = <&ps_avd_sys>;
    }};
    video-codec@269070000 {{
        status = "disabled";
        reg = <{reg}>;
        reg-names = {labels};
        interrupt-parent = <&aic>;
        interrupts = <0 317 4 0 318 4>;
        iommus = <&lab_dart 0>;
        power-domains = <&ps_avd_sys>;
        resets = <&ps_avd_sys>;
    }};
}};
'''
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d/'lab.dts').write_text(overlay)
        call('dtc','-@','-I','dts','-O','dtb','-o',d/'lab.dtbo',d/'lab.dts')
        merged = d/'merged'
        call('fdtoverlay','-i',base,'-o',merged,d/'lab.dtbo')
        def get(node, prop, typ='u'):
            return call('fdtget','-t',typ,merged,node,prop)
        v, io = '/soc/video-codec@269070000','/soc/iommu@269010000'
        power = get(get('/__symbols__','ps_avd_sys','s'),'phandle')
        for node in (v,io):
            require(get(node,'status','s') == 'disabled' and
                    'compatible' not in call('fdtget','-p',merged,node).split(), 'binding')
            require(get(node,'power-domains') == power, 'power')
        require(get(v,'reg') == reg and get(v,'reg-names','s').split()==names, 'reg')
        require(get(v,'interrupts')=='0 317 4 0 318 4' and get(io,'interrupts')=='0 324 4', 'irq')
        require(get(v,'iommus')==get(io,'phandle')+' 0' and get(v,'resets')==power, 'links')
        print('PASS disabled only, J210 IRQ 317/318/324, SID 0, unverified A12X windows:',
              dict(zip(names,[hex(0x200000000+a) for a,_ in windows])))


if __name__ == '__main__':
    audit()
