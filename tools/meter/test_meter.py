import unittest
from collector import Activity,EVENT
from panel import usage,gpu_label
from install import desktop


class TestMeter(unittest.TestCase):
    def test_gpu_label(self):
        self.assertEqual(gpu_label((None,None,None)),'等待采集')
        self.assertEqual(gpu_label((0,0,0)),'空闲')
        self.assertEqual(gpu_label((0,2,0)),'短任务')
        self.assertEqual(gpu_label((0.04,1,1)),'短任务')
        self.assertEqual(gpu_label((24,320,0)),'有任务')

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

    def test_finger_events(self):
        import ctypes as c
        from orbit import Contact
        contact=Contact()
        event=(c.c_int*16)()
        def feed(kind,finger,x):
            event[0]=kind
            c.cast(event,c.POINTER(c.c_int64))[2]=finger
            c.cast(event,c.POINTER(c.c_float))[6]=x
            contact.event(event)
            return contact.consume()
        self.assertEqual(feed(0x700,12,0),26)
        self.assertEqual(feed(0x702,12,.75),600)
        self.assertEqual(feed(0x700,99,.1),600)
        self.assertEqual(feed(0x701,99,.1),600)
        self.assertEqual(feed(0x702,12,1),774)
        self.assertEqual(feed(0x701,12,0),774)
        self.assertIsNone(feed(0x702,12,.5))
        self.assertEqual(feed(0x700,12,.5),400)
        event[0],event[3]=0x200,13
        contact.event(event)
        self.assertIsNone(contact.consume())

    def test_mouse_and_emulation(self):
        import ctypes as c
        from orbit import Contact
        contact=Contact()
        event=(c.c_int*16)()
        event[0],event[3],event[4],event[5]=0x401,-1,1,300
        contact.event(event)
        self.assertIsNone(contact.consume())
        event[3]=0
        contact.event(event)
        self.assertEqual(contact.consume(),300)
        event[0],event[5]=0x400,660
        contact.event(event)
        self.assertEqual(contact.consume(),660)
        event[0]=0x402
        contact.event(event)
        self.assertEqual(contact.consume(),660)
        self.assertIsNone(contact.consume())

    def test_menu(self):
        self.assertNotIn('gpu-session',desktop(False))
        self.assertIn('gpu-session.py run',desktop(True))
        self.assertNotIn('sudo',desktop(True)+desktop(False))


if __name__=='__main__':
    unittest.main()
