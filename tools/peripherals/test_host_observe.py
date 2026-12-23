from pathlib import Path
import runpy
import tempfile
import unittest

m=runpy.run_path(str(Path(__file__).with_name('host-observe.py')))


class Host(unittest.TestCase):
    def test_identity_only(self):
        classify=m['classify']
        for data,kind in [(b'\x11\xf0','camera-usb2'),(b'\x18\xfe','camera-usb3'),(b'\0\0','unknown')]:
            self.assertEqual(classify(128,128,data),kind)
            for a,b in [(0,0),(128,192),(-1,-1)]:
                self.assertEqual(classify(a,b,data),'unstable-or-absent')

    def test_port_power_and_topology(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            devices=root/'bus/usb/devices'
            devices.mkdir(parents=True)
            host=root/'239200000.ehci'
            port=host/'usb1/1-0:1.0/usb1-port1'
            port.mkdir(parents=True)
            (port/'state').write_text('not attached')
            (devices/'1-0:1.0').symlink_to(port.parent)
            (devices/'usb1').symlink_to(port.parent.parent)
            (port.parent.parent/'bDeviceClass').write_text('09')
            state=m['snapshot'](root)
            self.assertEqual(state['ports'],['not attached'])
            self.assertEqual(state['downstream'],0)
            self.assertEqual(state['accessory_request'],'unknown')
            control=root/'kernel/j210_acc_pwr/control'
            control.parent.mkdir(parents=True)
            control.write_text('on=1 bm3=1')
            for base,name in [(host,'1-1'),(host,'1-1.2'),(root,'3-1')]:
                entry=base/name
                entry.mkdir()
                (entry/'bDeviceClass').write_text('09')
                (devices/name).symlink_to(entry)
            state=m['snapshot'](root)
            self.assertEqual(state['downstream'],2)
            self.assertEqual(state['accessory_request'],'1')

    def test_usb_scope(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            devices=root/'bus/usb/devices'
            devices.mkdir(parents=True)
            for i,host in enumerate(('239200000.ehci','239300000.ohci','unrelated')):
                entry=root/host/'interface'
                entry.mkdir(parents=True)
                (entry/'bInterfaceClass').write_text('08' if i==1 else '03')
                if i==0:(entry/'driver').symlink_to(root)
                (devices/f'{i}-1:1.0').symlink_to(entry)
            self.assertEqual(m['snapshot'](root)['interfaces'],[('hid',True),('storage',False)])

if __name__=='__main__':unittest.main()
