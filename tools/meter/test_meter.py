import unittest
from collector import Activity,EVENT
from panel import usage
from install import desktop


class TestMeter(unittest.TestCase):
    def test_overlap(self):
        m=Activity(0)
        m.event(.1,b'run',b'a')
        m.event(.2,b'run',b'b')
        m.event(.5,b'done',b'a')
        m.event(.8,b'done',b'b')
        busy,jobs,active=m.sample(1)
        self.assertAlmostEqual(busy,70)
        self.assertEqual((jobs,active),(2,0))

    def test_cross_interval(self):
        m=Activity(0)
        m.event(.75,b'run',b'a')
        self.assertEqual(m.sample(1),(25,1,1))
        m.event(1.5,b'done',b'a')
        self.assertEqual(m.sample(2),(50,0,0))
        self.assertEqual(m.sample(3),(0,0,0))

    def test_events(self):
        run=b' 45.12345: drm_sched_job_run: dev=206400000.gpu, fence=23:4, ring=agx, job count:0'
        self.assertEqual(EVENT.search(run).groups(),(b'45.12345',b'run',b'23:4'))
        self.assertIsNone(EVENT.search(run.replace(b'agx',b'other')))
        self.assertIsNone(EVENT.search(run.replace(b'2064',b'4064')))
        self.assertEqual(EVENT.search(b' 45.2: drm_sched_job_done: fence=23:4 signaled')[3],b'23:4')

    def test_cpu(self):
        self.assertEqual(usage([(100,80),(5,0)],[(200,100),(5,0)]),[80,None])

    def test_menu(self):
        self.assertNotIn('gpu-session',desktop(False))
        self.assertIn('gpu-session.py run',desktop(True))
        self.assertNotIn('sudo',desktop(True)+desktop(False))


if __name__=='__main__':
    unittest.main()
