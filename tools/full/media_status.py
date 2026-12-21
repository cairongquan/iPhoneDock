"""J210 media binding checks. Read sysfs and modules.alias, never probe the I2C bus."""
from pathlib import Path
import os
import struct
import re


def avdc(header):
    # AVD2 avd-drv.c at 189dc4e4c75b. Format only, no hardware compatibility claim.
    if len(header)<0x500 or header[0x400:0x404]!=b'AVDc':
        return None
    return struct.unpack_from('<I',header,0x404)[0]


def read(path):
    return path.read_bytes().rstrip(b'\0') if path.is_file() else b''


def resolve(dt, label):
    path = read(dt/'__symbols__'/label).decode()
    if not path.startswith('/soc/') or '..' in path:
        raise ValueError('missing J210 DT symbol '+label)
    return dt/path[1:]


def tx1a(mca,sio):
    names = read(mca/'dma-names').split(b'\0')
    data = (mca/'dmas').read_bytes() if (mca/'dmas').is_file() else b''
    if b'tx1a' not in names or len(data)!=8*len(names):
        return False
    offset = 8*names.index(b'tx1a')
    return data[offset:offset+8]==(sio/'phandle').read_bytes()+struct.pack('>I',44)


def media_routes(dt,bus,aliases):
    # Only inspect DT and module metadata. A matching address is not a codec ID.
    targets=sorted(set(re.findall(r'apple,(t[0-9]+)-avd(?=c[*]|\s)',aliases.lower())))
    addresses=sorted({addr for reg in bus.glob('*/reg')
                      if (addr:=int.from_bytes(reg.read_bytes(),'big')) in (0x39,0x3a)})
    pinctrl=resolve(dt,'pinctrl_ap')
    count=int.from_bytes(read_raw(pinctrl/'apple,npins'),'big')
    return dict(avd_targets=targets,avd_alias='t8020' in targets,
                avd_dart=any(dt.glob('soc/*@269010000')),
                amp_addresses=addresses,ap_pins=count,
                i2c2_pins_mapped=bool(read_raw(bus/'pinctrl-0')) and
                    read_raw(bus/'pinctrl-0')==read_raw(resolve(dt,'i2c2_pins')/'phandle'))


def read_raw(path):
    return path.read_bytes() if path.is_file() else b''


def speaker_route(dt,mca,sio,bus,aliases,devices=Path('/sys/bus/i2c/devices')):
    # Match actual OF nodes. Linux adapter numbers are not DT controller numbers.
    cpu_phandle=read_raw(mca/'phandle')
    clock=read_raw(resolve(dt,'nco')/'phandle')
    nco1=(len(clock)==4 and read_raw(mca/'clocks')[8:16]==clock+struct.pack('>I',1))
    shim=read_raw(sio/'apple,dma-configs')
    tx=struct.pack('>8I',44,33,0,192,96,0,0,0)
    # apple-sio-rtkit keeps only the first record of each endpoint.
    first=next((shim[i:i+32] for i in range(0,len(shim),32)
                if shim[i:i+4]==tx[:4]),None)
    endpoints={}
    for child in bus.iterdir():
        if not child.is_dir():
            continue
        reg=int.from_bytes(read_raw(child/'reg'),'big')
        if reg in (0x39,0x3a):
            endpoints[reg]=child
    bound=set()
    named=set()
    for dev in devices.glob('*-003[9a]'):
        if (dev/'driver').is_dir():
            node=(dev/'of_node').resolve()
            bound.add(node)
            # Driver name is evidence of binding only, never proof of protection.
            if re.fullmatch(r'(?:snd[-_]soc[-_])?max98728b?',(dev/'driver').resolve().name.lower()):
                named.add(node)
    attached=sum(child.resolve() in bound for child in endpoints.values())
    cards=[f.parent for f in dt.glob('*/compatible')
           if b'apple,t8020-speakers' in read(f).split(b'\0')]
    route=protected=False
    if len(cards)==1:
        card=cards[0]
        protected=(card/'apple,needs-speaker-protection').is_file()
        ports=read_raw(card/'cpu/sound-dai')
        amps=[read_raw(endpoints[a]/'phandle') for a in (0x3a,0x39) if a in endpoints]
        route=(len(cpu_phandle)==4 and ports==cpu_phandle+struct.pack('>I',7)+cpu_phandle+struct.pack('>I',1)
               and len(set(amps))==2 and all(len(x)==4 for x in amps)
               and read_raw(card/'codec/sound-dai')==b''.join(amps))
    return dict(nco1=nco1,shim44=len(shim)%32==0 and first==tx,
                speaker_alias='apple,t8020-speakers' in aliases,speaker_nodes=len(cards),
                route_matches_candidate=route,protection_requested=protected,amp_bound=attached,
                max98728_bound=sum(child.resolve() in named for child in endpoints.values()))


def audio_runtime(sys=Path('/sys'), cmdline=Path('/proc/cmdline')):
    # Module options may originate in modprobe.d even on a clean command line.
    param=sys/'module/snd_soc_apple_t8020_speakers/parameters/unsafe_speakers'
    value=read(param).strip().upper()
    state={b'Y':'on', b'N':'off'}.get(value,'unknown' if param.parent.parent.exists() else 'unloaded')
    flags=read(cmdline).lower().replace(b'-',b'_').split()
    bypass=any(x.split(b'=')[0].split(b'.')[-1]==b'unsafe_speakers' and
               x.partition(b'=')[2] not in (b'0',b'n',b'false',b'off') for x in flags)
    sio=sys/'bus/platform/devices/236400000.dma-controller'
    channels=[c for c in (sys/'class/dma').glob('dma*chan44')
              if sio.is_dir() and (c/'device').resolve()==sio.resolve()]
    busy=read(channels[0]/'in_use').strip() if len(channels)==1 else b''
    return dict(unsafe_module=state,unsafe_cmdline=bypass,
                sio44={b'0':'idle',b'1':'busy'}.get(busy,'unknown'))


def inventory():
    dt=Path('/sys/firmware/devicetree/base')
    if b'apple,j210' not in read(dt/'compatible').split(b'\0'):
        raise ValueError('not J210')
    aliases=(Path('/lib/modules')/os.uname().release/'modules.alias').read_text().lower()
    mca,sio,bus,domain=[resolve(dt,n) for n in ('mca','sio','i2c2','ps_avd_sys')]
    def bound(address):
        driver=Path('/sys/bus/platform/devices')/address/'driver'
        return driver.resolve().name if driver.exists() else None
    firmware=[]
    for path in Path('/lib/firmware/apple').glob('avd-fw-*.bin'):
        with path.open('rb') as f:
            firmware.append(avdc(f.read(0x500)))
    return dict(**audio_runtime(),mca=bound('238400000.i2s'),sio=bound('236400000.dma-controller'),
                dma_property=(mca/'dmas').is_file(),tx1a_44=tx1a(mca,sio),
                shim=(sio/'apple,dma-configs').is_file(),
                i2c2=read(bus/'status').decode() or 'implicit',
                max98728_alias='max98728' in aliases,
                avd_domain=domain.is_dir(),avd_node=any(dt.glob('soc/video-codec@*')),
                **media_routes(dt,bus,aliases),
                **speaker_route(dt,mca,sio,bus,aliases),
                avd2_files=len(firmware),avdc_headers=sum(x is not None for x in firmware))


if __name__=='__main__':
    import json
    print(json.dumps(inventory()))
