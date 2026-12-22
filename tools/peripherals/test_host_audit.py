import importlib.util
from pathlib import Path
import struct
import unittest

spec=importlib.util.spec_from_file_location('host_audit',Path(__file__).with_name('j210-host-audit.py'))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def cells(*values):
    return struct.pack('<%dI'%len(values),*values)


def fixture():
    nodes={
        'spmi/spmi-pmu':{'compatible':b'pmu,spmi\0pmu,d2652\0'},
        'usb-complex/usb-ehci0':{'reg':cells(0x200000,0,0x10000,0,0x20,0,4,0),'interrupts':cells(446)},
        'usb-complex/usb-ohci0':{'reg':cells(0x300000,0,0x10000,0,0x20,0,4,0),'interrupts':cells(447)},
        'i2c3':{'reg':cells(0x3501c000,0,0x1000,0),'clock-gates':cells(0x44)},
        'i2c3/tristar':{'reg':cells(0x1a,0x9c4,0,0),'compatible':b'tristar,cbtl1612\0'},
    }
    nodes['i2c3/tristar']['dock']=cells(90)
    nodes['smc/iop-smc-nub/smc-pmu']={'AAPL,phandle':cells(82)}
    nodes['@dock']={'AAPL,phandle':cells(90)}
    for field,index in [('acc_pwr',0),('acc_sw_en',0x05000000),
                        ('acc_sleep_pwr',0x05020000),('acc_sw_ldobm3_en',0x05010000)]:
        nodes['@dock']['function-'+field]=cells(82)+b'4WKp6DLr'+cells(index)
    for i,(controller,mapper) in enumerate((('device','dev'),('ehci0','ehci'),('ohci0','ohci'))):
        nodes.setdefault('usb-complex/usb-'+controller,{})['iommu-parent']=cells(10+i)
        nodes['dart-usb/mapper-usb'+mapper]={'AAPL,phandle':cells(10+i),'reg':cells(i)}
    return nodes


class HostAudit(unittest.TestCase):
    def test_resources_stay_unverified(self):
        r=m.resources(fixture())
        self.assertEqual(r['tristar']['controller'],0x3501c000)
        self.assertFalse(r['ready_for_host_boot'])

    def test_dock_ownership(self):
        nodes=fixture()
        self.assertFalse(m.resources(nodes)['accessory_power']['validated_for_writes'])
        nodes['@dock']['function-acc_pwr']=nodes['@dock']['function-acc_sw_en']
        with self.assertRaises(ValueError):m.resources(nodes)
        nodes=fixture()
        nodes['i2c3/tristar']['dock']=cells(1)
        with self.assertRaises(ValueError):m.resources(nodes)

    def test_reject_wrong_dart(self):
        for name,key,value in [('dart-usb/mapper-usbehci','reg',2),
                               ('usb-complex/usb-ohci0','iommu-parent',10)]:
            nodes=fixture()
            nodes[name][key]=cells(value)
            with self.assertRaises(ValueError):m.resources(nodes)

    def test_other_pmu_rejected(self):
        nodes=fixture()
        nodes['spmi/spmi-pmu']['compatible']=b'pmu,d2365'
        with self.assertRaises(ValueError):m.resources(nodes)

    def test_other_board_bus_rejected(self):
        nodes=fixture()
        nodes['i2c3']['reg']=cells(0x3ed08000,2,0x1000,0)
        with self.assertRaises(ValueError):m.resources(nodes)

    def test_bad_dma_window_or_irq_rejected(self):
        for field,value in [('reg',cells(0x200000,0,0x20000,0)),('interrupts',cells(451))]:
            nodes=fixture()
            nodes['usb-complex/usb-ehci0'][field]=value
            with self.assertRaises(ValueError):m.resources(nodes)


if __name__=='__main__':unittest.main()
