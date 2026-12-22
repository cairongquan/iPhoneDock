import runpy
from pathlib import Path
import unittest
from unittest.mock import patch

m=runpy.run_path(str(Path(__file__).with_name('touch-window.py')))


class Timing(unittest.TestCase):
    def test_times(self):
        self.assertEqual(m['summary']([]),{'count':0})
        self.assertEqual(m['summary'](list(range(1,21))),{'count':20,'median_ms':10.5,'p95_ms':19})
        self.assertEqual(m['summary']([1,4,3])['p95_ms'],4)

    def test_clock_rollover(self):
        with patch('time.monotonic_ns',return_value=(2**32+9)*1000000):
            self.assertEqual(m['elapsed'](2**32-1),10)

    def test_not_a_desktop(self):
        with patch.dict('os.environ',{'DISPLAY':':99'}):
            for name in ('touch-window.py','power-window.py'):
                with self.assertRaises(RuntimeError):
                    runpy.run_path(str(Path(__file__).with_name(name)))['main']()

if __name__=='__main__':unittest.main()
