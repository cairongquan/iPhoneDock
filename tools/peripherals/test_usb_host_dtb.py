"""Offline checks for the dedicated J210 USB Host DTB test. No device writes."""
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib
import os
import unittest

prepare = run_path(str(Path(__file__).with_name('install-usb-host-dtb.py')))['prepare']
observe = run_path(str(Path(__file__).with_name('usb-host-dtb-observe.py')))['snapshot']
BASE = Path('build/full/j210-gpu-dma.dtb')
TEST = Path('build/277/j210-usb-host-dtb.dtb')
PIN = '93966525a7df2337b3504f74d1f11c457ebbe8a7fdc5717638c918e25013f15a'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(BASE.is_file() and TEST.is_file(), 'dedicated DTB cache absent')
class UsbHostDtb(unittest.TestCase):
    def boot(self, root):
        for folder in ('loader/entries', 'j210-gpu-dma', 'debian'):
            (root / folder).mkdir(parents=True)
        (root / 'j210-gpu-dma/t8020-j210.dtb').write_bytes(BASE.read_bytes())
        (root / 'debian/vmlinuz').write_bytes(b'kernel')
        (root / 'debian/initrd').write_bytes(b'initrd')
        (root / 'loader/loader.conf').write_text('default debian-22a31a18-*\n')
        (root / 'loader/entries/j210-gpu-dma.conf').write_text(
            'title Debian j210-gpu-dma\n'
            'linux /debian/vmlinuz\n'
            'initrd /debian/initrd\n'
            'devicetree /j210-gpu-dma/t8020-j210.dtb\n'
            'options quiet j210.gpu_apps=1\n'
        )

    def test_hash_and_daily_tree(self):
        self.assertEqual(sha(TEST), PIN)
        self.assertEqual(sha(BASE), 'b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191')

    def test_install_keeps_originals(self):
        tree = TEST.read_bytes()
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.boot(root)
            original = (root / 'loader/entries/j210-gpu-dma.conf').read_text()
            prepare(root, tree, False)
            self.assertFalse((root / 'j210-usb-host-dtb').exists())
            with patch('os.sync', side_effect=OSError), self.assertRaises(OSError):
                prepare(root, tree, True)
            self.assertFalse((root / 'loader/entries/j210-usb-host-dtb.conf').exists())
            with patch('os.sync'):
                text = prepare(root, tree, True)
            self.assertEqual((root / 'loader/entries/j210-gpu-dma.conf').read_text(), original)
            self.assertEqual((root / 'loader/entries/j210-usb-host-dtb.conf').read_text(), text)
            self.assertIn('devicetree /j210-usb-host-dtb/t8020-j210.dtb', text)
            self.assertEqual((root / 'j210-usb-host-dtb/t8020-j210.dtb').read_bytes(), tree)
            self.assertEqual((root / 'loader/loader.conf').read_text(), 'default debian-22a31a18-*\n')
            with self.assertRaises(ValueError):
                prepare(root, tree, True)

    def test_rejects_wrong_tree(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.boot(root)
            with self.assertRaises(ValueError):
                prepare(root, BASE.read_bytes(), False)


class UsbHostObserve(unittest.TestCase):
    def test_snapshot_reads_status_only(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            dt = root / 'sys/firmware/devicetree/base/soc/bus@239000000'
            for name, status in (
                ('ehci@239200000', b'okay\0'),
                ('ohci@239300000', b'okay\0'),
                ('usbdev@239100000', b'disabled\0'),
            ):
                (dt / name).mkdir(parents=True)
                (dt / name / 'status').write_bytes(status)
            sysfs = root / 'sys'
            (sysfs / 'bus/usb/devices').mkdir(parents=True)
            (sysfs / 'bus/platform/devices').mkdir(parents=True)
            (sysfs / 'class/udc').mkdir(parents=True)
            info = observe(root, sysfs)
            self.assertEqual(info['ehci'], 'okay')
            self.assertEqual(info['ohci'], 'okay')
            self.assertEqual(info['usbdev'], 'disabled')
            self.assertEqual(info['hosts'], 0)
            self.assertEqual(info['dwc2_bound'], 0)


if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parents[2])
    unittest.main()
