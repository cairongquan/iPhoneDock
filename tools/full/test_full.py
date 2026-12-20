"""Repository-only guards. Optional install simulation with local inputs."""
import run
from pathlib import Path
from tempfile import TemporaryDirectory
from runpy import run_path
from unittest.mock import patch
import unittest


class TestFull(unittest.TestCase):
    def test_media(self):
        from media_status import avdc,tx1a,resolve
        header=bytes(0x400)+b'AVDc'+bytes([7])+bytes(251)
        self.assertEqual(avdc(header),7)
        self.assertIsNone(avdc(header[:-1]))
        self.assertIsNone(avdc(bytes(0x500)))
        with TemporaryDirectory() as root:
            dt=Path(root)
            (dt/'__symbols__').mkdir()
            (dt/'__symbols__/mca').write_bytes(b'/soc/i2s@238400000\0')
            mca=resolve(dt,'mca')
            mca.mkdir(parents=True)
            self.assertFalse(tx1a(mca,dt))
            (dt/'phandle').write_bytes(bytes([0,0,0,121]))
            (mca/'dma-names').write_bytes(b'tx1a\0')
            (mca/'dmas').write_bytes(bytes([0,0,0,121,0,0,0,44]))
            self.assertTrue(tx1a(mca,dt))
            (mca/'dmas').write_bytes(bytes([0,0,0,121,0,0,0,45]))
            self.assertFalse(tx1a(mca,dt))

    def test_dimensions(self):
        import sys
        sys.path.insert(0,'tools/perf')
        from device import dimensions
        for w,h in [(1536,2048),(2048,1536)]:
            self.assertEqual(dimensions(f'Screen 0: current {w} x {h}, maximum 4096 x 4096'),(w,h))
        with self.assertRaises(ValueError):
            dimensions('current 1024 x 768,')

    def test_overlap(self):
        import sys
        sys.path.insert(0,'tools/perf')
        from device import overlap
        samples = [(1,3,10)]*6
        self.assertTrue(overlap(1.1,2,samples))
        for bad in [(1.2,3,10),(1,1.9,10),(1,3,0)]:
            self.assertFalse(overlap(1.1,2,samples[:5]+[bad]))
        self.assertFalse(overlap(1.1,2,samples[:5]))

    def test_log(self):
        good = 'GPU firmware 20g81\nagx 206400000.gpu: firmware up\n'
        self.assertTrue(run.healthy(good))
        self.assertFalse(run.healthy(''))
        for error in ('GPU wedged','render stuck in its TA job','dart fault','agx gpu: panic'):
            self.assertFalse(run.healthy(good+error))

    @unittest.skipUnless(Path('build/full/j210-full.dtb').exists() and
                         Path('build/tablet/radio-candidates').exists(),'private cache absent')
    def test_install(self):
        prepare = run_path('tools/peripherals/install-full.py')['prepare']
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folders = ['loader/entries','j210-wifi-power','firmware','stage']
            for folder in folders:
                (root/folder).mkdir(parents=True)
            for p in Path('build/tablet/radio-candidates').glob('brcmbt4377b2-apple,meekoa-m.*'):
                (root/'stage'/p.name).write_bytes(p.read_bytes())
            (root/'stage/j210-full.dtb').write_bytes(Path('build/full/j210-full.dtb').read_bytes())
            (root/'j210-wifi-power/t8020-j210.dtb').write_bytes(Path('build/touch/j210-wifi-power.dtb').read_bytes())
            (root/'loader/loader.conf').write_text('default debian-22a31a18-*\n')
            source = root/'loader/entries/j210-wifi-power.conf'
            config = 'title Debian j210-wifi-power\ndevicetree /j210-wifi-power/t8020-j210.dtb\n'
            source.write_text(config)
            args = (root,root/'firmware',root/'stage')
            prepare(*args,False)
            with patch('os.sync',side_effect=OSError),self.assertRaises(OSError):
                prepare(*args,True)
            self.assertFalse(list((root/'firmware').iterdir()))
            with patch('os.sync'):
                prepare(*args,True)
            self.assertEqual(source.read_text(),config)
            self.assertEqual((root/'loader/entries/j210-full.conf').read_text(),config.replace('wifi-power','full'))
            with self.assertRaises(ValueError):
                prepare(*args,True)


if __name__=='__main__':
    unittest.main()
