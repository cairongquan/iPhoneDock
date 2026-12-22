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
