"""Reconcile the pinned J210 ADT and full DTB. Never install or enable a node."""
from pathlib import Path
import runpy
import struct
from tempfile import TemporaryDirectory

lab = runpy.run_path('tools/perf/avd-lab.py')
require, call = lab['require'], lab['call']
base = Path('build/full/j210-full.dtb')
lab['pinned'](base,'048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8')
board = runpy.run_path('tools/peripherals/j210-board.py')
nodes = board['load'](Path.home()/'Library/Caches/orchard/files'/('sha256-'+board['PIN']))


def cells(data):
    return struct.unpack('<%dI' % (len(data)//4), data)


def get(dt, node, prop, typ='s'):
    return call('fdtget','-t',typ,dt,node,prop)


def symbol(name):
    return get(base,'/__symbols__',name)


def power():
    # J210 PMGR entries are 48 bytes, controller ID at +3, label at +32.
    pmgr = nodes['pmgr']
    raw = pmgr['devices']
    require(len(raw)==167*48,'PMGR layout')
    devices = {r[3]:r for r in (raw[i:i+48] for i in range(0,len(raw),48))}
    require(len(devices)==167,'PMGR ID collision')
    def device(index, name):
        entry = devices[index]
        require(entry[32:].rstrip(b'\0')==name.encode(), name)
        return entry
    avd = nodes['avd']
    reset = avd['function-avd_reset']
    require(reset[:4]==pmgr['AAPL,phandle'] and reset[4:8]==b'TSRA','reset reference')
    domain = cells(reset)[2]
    entry = device(domain,'AVD_SYS')
    parent = entry[4]
    device(parent,'MMX')
    gate, nominal, maximum = cells(avd['power-gates'])
    require(cells(avd['clock-gates'])==(gate,nominal,maximum),'AVD clock and power gate mapping')
    require(cells(avd['clock-ids'])==(342,),'AVD clock reference')
    dart, = cells(nodes['dart-avd']['power-gates'])
    for i,name in [(gate,'AVD-SYS-V'),(dart,'AVD-DART')]:
        require(device(i,name)[4]==domain,'parent '+name)
    device(nominal,'AVD-SOC-VNOM')
    device(maximum,'AVD-SOC-VMAX')
    ps = symbol('ps_avd_sys')
    require(get(base,ps,'power-domains','x')==get(base,symbol('ps_mmx'),'phandle','x'),'MMX parent')
    offset = cells(pmgr['ps-regs'])[entry[11]*3+1]+entry[10]*8
    require(get(base,ps,'reg','x')==f'{offset:x} 4','PMGR offset')
    print(f'AVD reset -> PMGR {domain:#x} AVD_SYS @{offset:#x} -> MMX {parent:#x}')
    print('AVD-DART and AVD-SYS-V share AVD_SYS parent. Voltage votes and sequence unverified.')


def speaker():
    mca = nodes['mca1/mca1a']
    require(mca['dma-parent']==nodes['sio/iop-sio-nub/sio-dma']['AAPL,phandle'],'SIO')
    require(cells(mca['function-i2s_route'])[2:4]==(0x61756432,0x70696e31),'route')
    left,right = [nodes['i2c2/audio-speaker-cn-'+side] for side in ('left','right')]
    require(left['speaker1']==right['AAPL,phandle'],'pair')
    require([cells(amp['reg'])[0] for amp in (left,right)]==[0x3a,0x39],'address')
    reset=left['function-reset']
    require(reset[:4]==nodes['gpio']['AAPL,phandle'] and reset[4:8]==b'OIPG'
            and cells(reset)[2]==207,'speaker reset reference')
    require(left['interrupt-parent']==nodes['gpio']['AAPL,phandle']
            and cells(left['interrupts'])[0]==209,'interrupt reference')
    bus=nodes['i2c2']
    pins=[cells(bus['gpio-iic_'+k])[0] for k in ('scl','sda')]
    require(pins==[128,120],'speaker bus pins')
    pinmux=get(base,symbol('i2c2_pins'),'pinmux','u')
    require(pinmux==' '.join(str(0x10000|pin) for pin in pins),'pinmux mismatch')
    require(get(base,symbol('i2c2'),'pinctrl-0','x')==get(base,symbol('i2c2_pins'),'phandle','x'),'pin mapping')
    require(mca['external-power-provider']==mca['dma-parent'],'SIO provider')
    require(cells(nodes['mca-switch']['numClusters'])==(6,) and
            mca['function-i2s_route'][:4]==nodes['mca-switch']['AAPL,phandle'],'switch reference')
    clk=mca['function-mclk_frequency']
    require(clk[:4]==nodes['nco']['AAPL,phandle'] and cells(clk)[2]==1,'NCO channel')
    require(get(base,symbol('mca'),'clocks','u').split()[2:4]==
            [get(base,symbol('nco'),'phandle','u'),'1'],'MCA1 clock')
    data=nodes['mca1/mca1a/audio-speaker-cn-left']
    require(data['compatible'].rstrip(b'\0')==b'audio-data,max98728','speaker data model')
    require(cells(data['reg'])[3:8]==(0x10080,0,3,15,0x10100402),'J210 data layout changed')
    print('SCL 128, SDA 120, IRQ 209, MCA1 NCO1. TDM interpretation not confirmed.')
    sizes={'tdm-config':12,'speaker-calib':29,'speaker-protection':4,
           'speaker-config':40,'speaker-eq':12,'bde-config':64,'path-config':16}
    require(all(len(left[k])==v and k not in right for k,v in sizes.items()),'paired speaker metadata')
    print('Left node contains paired metadata, GPIO reference 207. No calibration decoded.')
    records = list(struct.iter_unpack('<8I',mca['dma-channels']))
    tx, = [r for r in records if r[:2]==(0x2c,0x21)]
    require(next(r for r in records if r[0]==44)==tx and tx[3]>tx[4],'SIO first record and threshold')
    require(tx[2:]==(0,0xc0,0x60,0,0,0),'J210 TX candidate')
    require(get(base,symbol('i2c2'),'status')=='disabled','bus')
    # A rehearsal only. Keep SIO and MCA disabled, with no codec or card.
    overlay = '''/dts-v1/;
    /plugin/;
    &sio { status = "disabled"; apple,dma-configs = <%s>; };
    &mca { status = "disabled"; dmas = <&sio %d>; dma-names = "tx1a"; };
    ''' % (' '.join(map(str,tx)),tx[0])
    with TemporaryDirectory() as tmp:
        src,obj,out = [Path(tmp)/name for name in ('lab.dts','lab.dtbo','lab.dtb')]
        src.write_text(overlay)
        call('dtc','-@','-I','dts','-O','dtb','-o',obj,src)
        topology=Path(tmp)/'topology.dtbo'
        call('dtc','-@','-I','dts','-O','dtb','-o',topology,'tools/peripherals/j210-speaker-lab.dtso')
        call('fdtoverlay','-i',base,'-o',out,obj,topology)
        card='/j210-speaker-lab'
        amps=[symbol('i2c2')+'/amplifier@'+a for a in ('3a','39')]
        for path in [card,*amps]:
            require(get(out,path,'status')=='disabled','speaker lab must stay disabled')
            props=set(call('fdtget','-p',out,path).splitlines())
            require(not (props-{'status','phandle','reg','#sound-dai-cells','apple,needs-speaker-protection'}),
                    'no codec or tuning properties permitted')
        require('apple,needs-speaker-protection' in call('fdtget','-p',out,card).splitlines(),'protection marker')
        ph=get(out,symbol('mca'),'phandle','u')
        require(get(out,card+'/cpu','sound-dai','u')==f'{ph} 7 {ph} 1','MCA front/back indices')
        require(get(out,card+'/codec','sound-dai','u').split()==
                [get(out,amp,'phandle','u') for amp in amps],'both endpoints')
        require([get(out,amp,'reg','x') for amp in amps]==['3a','39'],'left and right address')
        print('Disabled topology readback: PCM1 -> I2S1 -> two unbound endpoints. No playback.')
        sio,controller = symbol('sio'),symbol('mca')
        for path in [sio,controller,symbol('i2c2')]:
            require(get(out,path,'status')=='disabled','offline only')
        require(get(out,controller,'dmas','u')==get(out,sio,'phandle','u')+' 44','tx reference')
        require(get(out,controller,'dma-names')=='tx1a','tx name')
        require(tuple(map(int,get(out,sio,'apple,dma-configs','u').split()))==tx,'SIO config')
    print('MCA1a aud2 -> pin1, tx1a candidate SIO 44, paired MAX98728. Offline merge only.')


if __name__=='__main__':
    power()
    speaker()
