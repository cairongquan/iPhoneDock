import json
import tempfile
import unittest
from pathlib import Path
import report
import workspace


class Integration(unittest.TestCase):
    def test_session(self):
        props='Display=:0\nClass=user\nType=x11\nActive=yes\nLockedHint=no\n'
        self.assertTrue(report.active(props))
        for prop,bad in [('Active=yes','Active=no'),('Class=user','Class=greeter'),
                         ('LockedHint=no','LockedHint=yes'),('Display=:0','Display=:1')]:
            self.assertFalse(report.active(props.replace(prop,bad)))
        self.assertFalse(report.active(''))

    def test_xwayland(self):
        line='GL renderer: '+workspace.renderer+' (MESA_HONEYKRISP))\nxserver listening on display :2\n'
        self.assertEqual(workspace.nested_display(line,':0'),':2')
        self.assertIsNone(workspace.nested_display(line.replace('zink','llvmpipe'),':0'))
        for name in (':0',':2'):
            with self.assertRaises(ValueError):
                workspace.nested_display(line.replace(':2',name),':2.0')

    def test_static_frame(self):
        w=dict(display='Xvfb',compositor=True,application=True,samples=6,distinct=6)
        self.assertTrue(report.workspace_ok(w))
        for bad in (dict(distinct=1),dict(application=False),dict(compositor=False)):
            self.assertFalse(report.workspace_ok(dict(w,**bad)))

    def test_browser(self):
        b=dict(display='Xvfb',agx_open=True,samples=6,changing=6,verified=140)
        self.assertTrue(report.browser_ok(b,True))
        self.assertFalse(report.browser_ok(b,False))
        for bad in (dict(changing=1),dict(verified=2),dict(error='failure')):
            self.assertFalse(report.browser_ok(dict(b,**bad),True))

    def test_hardware(self):
        d=dict(path='avd_candidate',device='video1',frames=150)
        self.assertTrue(report.decoder_ok(d))
        self.assertFalse(report.decoder_ok(dict(d,frames=149)))
        self.assertFalse(report.decoder_ok(dict(d,device=None)))

    def test_virtual_not_physical(self):
        r=dict(agx=True,joint=True,surface='Xvfb 离屏')
        checks=report.summary(r)
        self.assertFalse(checks['内屏窗口回读']['ok'])
        self.assertTrue(checks['Vulkan 硬件绘制']['ok'])
        self.assertFalse(checks['内置扬声器']['ok'])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'result.json'
            self.assertEqual(report.save(path,r),3)
            self.assertEqual(json.loads(path.read_text())['checks'],checks)


if __name__=='__main__':
    unittest.main()
