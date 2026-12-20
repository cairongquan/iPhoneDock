"""J210 media binding checks. Read sysfs and modules.alias, never probe the I2C bus."""
from pathlib import Path
import os
import struct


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
    return dict(mca=bound('238400000.i2s'),sio=bound('236400000.dma-controller'),
                dma_property=(mca/'dmas').is_file(),tx1a_44=tx1a(mca,sio),
                shim=(sio/'apple,dma-configs').is_file(),
                i2c2=read(bus/'status').decode() or 'implicit',
                max98728_alias='max98728' in aliases,
                avd_domain=domain.is_dir(),avd_node=any(dt.glob('soc/video-codec@*')),
                avd_alias='apple,t8020-avd' in aliases,
                avd2_files=len(firmware),avdc_headers=sum(x is not None for x in firmware))


if __name__=='__main__':
    print(inventory())
