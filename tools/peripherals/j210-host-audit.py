"""Offline J210 USB host resource audit. No device or register writes."""
from pathlib import Path
import json
import runpy
import struct


def words(blob):
    if len(blob)%4:
        raise ValueError('unaligned property')
    return struct.unpack('<%dI'%(len(blob)//4),blob)


def resources(nodes):
    expected={
        'usb-complex/usb-ehci0':(0x200000,446),
        'usb-complex/usb-ohci0':(0x300000,447),
    }
    result={}
    for name,(offset,irq) in expected.items():
        node=nodes[name]
        reg=words(node['reg'])
        if reg[:4]!=(offset,0,0x10000,0) or words(node['interrupts'])!=(irq,):
            raise ValueError('unexpected J210 host resources')
        result[name.rsplit('/',1)[1]]={'offset':offset,'size':0x10000,'irq':irq}
    bus=nodes['i2c3']
    amp=nodes['i2c3/tristar']
    if (words(bus['reg'])!=(0x3501c000,0,0x1000,0) or words(bus['clock-gates'])!=(0x44,)
            or amp['compatible'].rstrip(b'\0')!=b'tristar,cbtl1612' or words(amp['reg'])[0]!=0x1a):
        raise ValueError('unexpected J210 Tristar route')
    result['tristar']={'bus':'i2c3','controller':0x3501c000,'clock_gate':0x44,'address':0x1a}
    result['ready_for_host_boot']=False
    result['unverified']=['DART streams 1/2 and bootloader mapping',
                          'AUSB role transition and device return',
                          'CBTL1612 accessory policy on J210',
                          'adapter power and charge-through']
    return result


def main():
    board=runpy.run_path(str(Path(__file__).with_name('j210-board.py')))
    path=Path.home()/'Library/Caches/orchard/files'/('sha256-'+board['PIN'])
    result=resources(board['load'](path))
    result['adt_sha256']=board['PIN']
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
