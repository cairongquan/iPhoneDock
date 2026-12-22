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
    return {
        'usb-complex/usb-ehci0':{'reg':cells(0x200000,0,0x10000,0,0x20,0,4,0),'interrupts':cells(446)},
        'usb-complex/usb-ohci0':{'reg':cells(0x300000,0,0x10000,0,0x20,0,4,0),'interrupts':cells(447)},
        'i2c3':{'reg':cells(0x3501c000,0,0x1000,0),'clock-gates':cells(0x44)},
        'i2c3/tristar':{'reg':cells(0x1a,0x9c4,0,0),'compatible':b'tristar,cbtl1612\0'},
    }


class HostAudit(unittest.TestCase):
    def test_resources_stay_unverified(self):
        r=m.resources(fixture())
        self.assertEqual(r['tristar']['controller'],0x3501c000)
        self.assertFalse(r['ready_for_host_boot'])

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
