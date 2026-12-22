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
    streams={}
    seen=set()
    for index,(controller,mapper) in enumerate((('device','dev'),('ehci0','ehci'),('ohci0','ohci'))):
        parent=words(nodes['usb-complex/usb-'+controller]['iommu-parent'])
        target=nodes['dart-usb/mapper-usb'+mapper]
        if (len(parent)!=1 or not parent[0] or parent in seen or
                parent!=words(target['AAPL,phandle']) or words(target['reg'])!=(index,)):
            raise ValueError('unexpected USB DART mapping')
        seen.add(parent)
        streams[controller]=index
    result['adt_streams']=streams
    bus=nodes['i2c3']
    tristar=nodes['i2c3/tristar']
    if b'pmu,d2652' not in nodes['spmi/spmi-pmu']['compatible'].split(b'\0'):
        raise ValueError('unexpected J210 PMU')
    result['pmu']='d2652'
    if (words(bus['reg'])!=(0x3501c000,0,0x1000,0) or words(bus['clock-gates'])!=(0x44,)
            or tristar['compatible'].rstrip(b'\0')!=b'tristar,cbtl1612' or words(tristar['reg'])[0]!=0x1a):
        raise ValueError('unexpected J210 Tristar route')
    result['tristar']={'bus':'i2c3','controller':0x3501c000,'clock_gate':0x44,'address':0x1a}
    # Dock accessory power belongs to SMC, independent of Tristar identification.
    dock=nodes['@dock']
    smc=nodes['smc/iop-smc-nub/smc-pmu']['AAPL,phandle']
    if len(smc)!=4 or smc==bytes(4) or tristar['dock']!=dock['AAPL,phandle']:
        raise ValueError('unexpected Tristar dock link')
    for prop,selector in [('acc_pwr',0),('acc_sw_en',0x05000000),
                          ('acc_sleep_pwr',0x05020000),('acc_sw_ldobm3_en',0x05010000)]:
        if dock['function-'+prop]!=smc+b'4WKp6DLr'+struct.pack('<I',selector):
            raise ValueError('unexpected dock SMC function')
    result['accessory_power']={'provider':'smc-pmu','key':'rLD6','validated_for_writes':False}
    result['ready_for_host_boot']=False
    result['unverified']=['Linux DMA ownership and runtime translation for host streams 1/2',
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
