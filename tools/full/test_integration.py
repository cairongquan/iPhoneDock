import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import report
import workspace


class Integration(unittest.TestCase):
    @patch('compositor_probe.subprocess.check_output')
    def test_overlay_foreground(self,call):
        import compositor_probe
        props='Display=:0\nClass=user\nType=x11\nActive=yes\nLockedHint=no\n'
        for session in [props,props.replace('user','greeter'),props.replace(':0',':1'),
                        props.replace('LockedHint=no','LockedHint=yes'),props.replace('yes','no')]:
            call.side_effect=['2',session]
            self.assertEqual(compositor_probe.foreground(),session==props)
        call.side_effect=['']
        self.assertFalse(compositor_probe.foreground())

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
        self.assertFalse(report.workspace_ok(w,'X11'))
        panel=dict(w,display='X11')
        self.assertTrue(report.workspace_ok(panel,'X11'))
        self.assertFalse(report.workspace_ok(panel))
        self.assertFalse(report.workspace_ok(dict(panel,error='lost foreground'),'X11'))
        for bad in (dict(distinct=1),dict(application=False),dict(compositor=False)):
            self.assertFalse(report.workspace_ok(dict(w,**bad)))

    def test_browser(self):
        b=dict(display='Xvfb',agx_open=True,samples=6,changing=6,verified=140)
        self.assertTrue(report.browser_ok(b,True))
        self.assertFalse(report.browser_ok(b,False))
        for bad in (dict(changing=1),dict(verified=119),dict(error='failure')):
            self.assertFalse(report.browser_ok(dict(b,**bad),True))

    def test_canvas_paths_are_separate(self):
        r=dict(browser_agx_compose=dict(display='Xvfb',agx_open=True,samples=6,changing=6,verified=120),
               browser_agx=dict(verified=2,error='webgl_check_failed',agx_open=True))
        r['browser_agx_detached']=dict(r['browser_agx_compose'])
        r['browser_agx_rebind']=dict(r['browser_agx_compose'])
        r['browser_agx_slot1']=dict(r['browser_agx_compose'])
        r['browser_agx_slot0']=dict(r['browser_agx'])
        checks=report.summary(r)
        self.assertTrue(checks['Firefox 属性位置 1 A12']['ok'])
        self.assertFalse(checks['Firefox 属性位置 0 A12']['ok'])
        self.assertTrue(checks['Firefox 未挂载合成 A12']['ok'])
        self.assertTrue(checks['Firefox 可见画布重绑 A12']['ok'])
        self.assertTrue(checks['Firefox 离屏合成 A12']['ok'])
        self.assertFalse(checks['Firefox 默认画布 A12']['ok'])

    def test_session_inheritance(self):
        browser=dict(display='Xephyr',agx_open=True,samples=6,changing=5,verified=120)
        xfce=dict(display='X11',compositor=True,application=True,samples=6,distinct=5,browser=browser)
        def accepted(**changes):
            return report.summary(dict(xfce=dict(xfce,**changes)))['嵌套 XFCE 继承 GPU 的 Firefox']['ok']
        self.assertTrue(accepted())
        self.assertFalse(accepted(compositor=False))
        self.assertFalse(accepted(error='lost foreground'))
        self.assertFalse(accepted(browser=dict(browser,display='Xvfb')))
        self.assertFalse(accepted(browser=dict(browser,agx_open=False)))
        self.assertFalse(report.browser_ok(browser,True))

    def test_media_routes(self):
        from media_status import media_routes
        with tempfile.TemporaryDirectory() as tmp:
            dt=Path(tmp)
            (dt/'__symbols__').mkdir()
            for label in ('pinctrl_ap','i2c2_pins'):
                (dt/'__symbols__'/label).write_bytes(('/soc/'+label).encode()+b'\0')
                (dt/'soc'/label).mkdir(parents=True)
            bus=dt/'bus'
            (bus/'child').mkdir(parents=True)
            (bus/'child/reg').write_bytes((57).to_bytes(4,'big'))
            (dt/'soc/pinctrl_ap/apple,npins').write_bytes((256).to_bytes(4,'big'))
            aliases='alias of:N*T*Capple,t8027-avdC* apple_avd2'
            r=media_routes(dt,bus,aliases)
            self.assertEqual(r['ap_pins'],256)
            self.assertEqual(r['amp_addresses'],[57])
            self.assertEqual(r['avd_targets'],['t8027'])
            self.assertFalse(r['avd_alias'])
            self.assertFalse(r['i2c2_pins_mapped'])
            for p in (bus/'pinctrl-0',dt/'soc/i2c2_pins/phandle'):
                p.write_bytes((512).to_bytes(4,'big'))
            r=media_routes(dt,bus,aliases.replace('8027','8020'))
            self.assertTrue(r['avd_alias'])
            self.assertTrue(r['i2c2_pins_mapped'])

    def test_native_pair(self):
        a=dict(target='texture',renderer='zink Apple A12',verified=120)
        b=dict(target='texture',renderer='llvmpipe',verified=120)
        def ok(cpu,agx):
            return report.summary(dict(gles_texture_cpu=cpu,gles_texture_agx=agx))['GLES texture']['ok']
        self.assertTrue(ok(b,a))
        self.assertFalse(ok(b,b))
        self.assertFalse(ok(b,dict(a,target='pbuffer')))
        self.assertFalse(ok(b,dict(a,verified=2)))

    def test_vao_requires_independent_results(self):
        cpu=dict(target='vao',renderer='llvmpipe',verified=120)
        agx=dict(target='vao',renderer='zink Apple A12',verified=120)
        r=dict(gles_vao_cpu=cpu,gles_vao_agx=agx,
               gles_vao_rebind_cpu=cpu,gles_vao_rebind_agx=agx)
        self.assertTrue(report.summary(r)['GLES vao']['ok'])
        self.assertFalse(report.summary(r)['GLES vao_rebind']['ok'])
        r['gles_vao_agx']=dict(agx,error='stale_triangle')
        self.assertFalse(report.summary(r)['GLES vao']['ok'])

    def test_glsl(self):
        import sys
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'perf'))
        from gles_compare import shaders
        v,f=shaders(Path(__file__).with_name('webgl.html').read_text())
        self.assertIn(b'attribute vec2 vertex',v)
        self.assertIn(b'uniform float shift',f)
        with self.assertRaises(ValueError):
            shaders('')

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
