"""Repository-only guards. Optional install simulation with local inputs."""
import run
from pathlib import Path
from tempfile import TemporaryDirectory
from runpy import run_path
from unittest.mock import patch
import unittest


class TestFull(unittest.TestCase):
    @patch('login_probe.time.sleep')
    @patch('login_probe.panel_env')
    def test_panel_startup(self,env,sleep):
        import login_probe
        env.side_effect=[{}, {}, {'DISPLAY':':0'}]
        self.assertEqual(login_probe.wait_panel(),{'DISPLAY':':0'})
        self.assertEqual(sleep.call_count,2)
        env.side_effect=None
        env.return_value={}
        sleep.reset_mock()
        self.assertEqual(login_probe.wait_panel(),{})
        self.assertEqual(sleep.call_count,30)

    def test_dma_entry(self):
        config=run_path('tools/peripherals/install-mca-tx.py')['config']
        base=('title Debian j210-full\nlinux /linux\ninitrd /initrd\n'
              'devicetree /j210-full/t8020-j210.dtb\noptions quiet\n')
        self.assertEqual(config(base),base.replace('j210-full','j210-gpu-dma')
                         .replace('options quiet','options quiet j210.gpu_apps=1'))
        for bad in (base+base,base.replace('quiet','unsafe_speakers=1'),
                    base.replace('quiet','j210.gpu_apps=1'),base.replace('j210-full','j210-audio')):
            with self.assertRaises(ValueError):
                config(bad)

    def test_login_and_transport_are_separate(self):
        from report import summary
        results=dict(foreground=True,login_gl='A12',media=dict(
            mca='apple-mca',sio='apple-sio-rtkit',tx1a_44=True,shim44=True,sio44='idle'))
        self.assertTrue(summary(results)['XFCE 面板环境 GL']['ok'])
        self.assertTrue(summary(results)['MCA 发送路径配置']['ok'])
        self.assertFalse(summary(results)['内置扬声器']['ok'])
        results['foreground']=False
        results['media']['shim44']=False
        self.assertFalse(summary(results)['XFCE 面板环境 GL']['ok'])
        self.assertFalse(summary(results)['MCA 发送路径配置']['ok'])

    def test_audio_runtime(self):
        from media_status import audio_runtime
        from report import summary
        with TemporaryDirectory() as folder:
            root=Path(folder)
            cmd=root/'cmdline'
            cmd.write_text('quiet')
            def check():
                return audio_runtime(root,cmd)
            self.assertEqual(check()['unsafe_module'],'unloaded')
            param=root/'module/snd_soc_apple_t8020_speakers/parameters/unsafe_speakers'
            param.parent.mkdir(parents=True)
            param.write_text('Y\n')
            self.assertFalse(check()['unsafe_cmdline'])
            self.assertIn('禁止试音',summary({'media':check()})['内置扬声器']['detail'])
            param.write_text('N\n')
            cmd.write_text('snd-soc-apple-t8020-speakers.unsafe_speakers=1')
            self.assertTrue(check()['unsafe_cmdline'])
            cmd.write_text('snd_soc_apple_t8020_speakers.unsafe_speakers=0')
            self.assertFalse(check()['unsafe_cmdline'])
            chan=root/'class/dma/dma0chan44'
            chan.mkdir(parents=True)
            (chan/'in_use').write_text('0\n')
            self.assertEqual(check()['sio44'],'unknown')
            sio=root/'bus/platform/devices/236400000.dma-controller'
            sio.mkdir(parents=True)
            (chan/'device').symlink_to(sio)
            self.assertEqual(check()['sio44'],'idle')
            self.assertFalse(summary({'media':check()})['内置扬声器']['ok'])

    @patch('builtins.print')
    @patch('run.subprocess.run')
    def test_online_dfu(self,call,output):
        result=run.subprocess.CompletedProcess
        call.side_effect=[result([],1,'','未找到唯一的 Debian USB 网卡'),result([],0,'DFU Mode','')]
        with self.assertRaisesRegex(SystemExit,'DFU.*iphonedock_test.sh full'):
            run.connect('online')
        self.assertEqual(call.call_count,2)
        self.assertIn('20 秒',output.call_args_list[0].args[0])

    @patch('builtins.print')
    @patch('run.time.sleep')
    @patch('run.subprocess.run')
    def test_boot_waits_for_usb(self,call,sleep,output):
        result=run.subprocess.CompletedProcess
        call.side_effect=[result([],1,'','未找到唯一的 Debian USB 网卡'),
                          result([],0,'test',''),result([],0)]
        ssh=run.connect('boot')
        self.assertIn('-oStrictHostKeyChecking=yes',ssh)
        self.assertIn('120 秒',output.call_args_list[0].args[0])
        sleep.assert_called_once()

    @patch('builtins.print')
    @patch('run.time.sleep')
    @patch('run.time.monotonic',side_effect=[0,0,0,6,6,6,20,20])
    @patch('run.subprocess.run',side_effect=run.subprocess.TimeoutExpired('usb',5))
    def test_online_timeout(self,call,clock,sleep,output):
        with self.assertRaisesRegex(SystemExit,'连接超时'):
            run.connect('online')
        self.assertIn('已等待 6 秒',output.call_args_list[1].args[0])

    def test_launcher_links(self):
        from launcher_probe import inventory
        with TemporaryDirectory() as folder:
            root=Path(folder)
            cfg=root/'xfconf/xfce-perchannel-xml/xfce4-panel.xml'
            cfg.parent.mkdir(parents=True)
            cfg.write_text("""<channel><property name="panels"><value value="2"/>
              <property name="panel-2"><property name="plugin-ids">
              <value value="4"/><value value="5"/><value value="6"/></property></property>
              </property><property name="plugins">
              <property name="plugin-4" value="launcher"><property name="items">
              <value value="test.desktop"/></property></property>
              <property name="plugin-5" value="launcher"/>
              <property name="plugin-7" value="launcher"/></property></channel>""")
            self.assertEqual(inventory(root),dict(launchers=2,empty=1,missing=1,unresolved=1))
            link=root/'panel/launcher-4/test.desktop'
            link.parent.mkdir(parents=True)
            link.touch()
            self.assertEqual(inventory(root)['missing'],0)

    def test_speaker_path(self):
        from media_status import speaker_route
        import struct
        def pack(*cells):
            return struct.pack('>'+str(len(cells))+'I',*cells)
        with TemporaryDirectory() as folder:
            dt=Path(folder)
            for name in ('__symbols__','soc/nco','mca','sio','bus/left','bus/right','devices','card/cpu','card/codec'):
                (dt/name).mkdir(parents=True)
            def check():
                return speaker_route(dt,dt/'mca',dt/'sio',dt/'bus','apple,t8020-speakers',dt/'devices')
            (dt/'__symbols__/nco').write_bytes(b'/soc/nco\0')
            (dt/'soc/nco/phandle').write_bytes(pack(71))
            (dt/'mca/clocks').write_bytes(pack(71,0,71,1))
            (dt/'mca/phandle').write_bytes(pack(55))
            (dt/'card/compatible').write_bytes(b'apple,t8020-speakers\0')
            (dt/'card/cpu/sound-dai').write_bytes(pack(55,7,55,1))
            (dt/'card/codec/sound-dai').write_bytes(pack(57,58))
            (dt/'card/apple,needs-speaker-protection').touch()
            (dt/'sio/apple,dma-configs').write_bytes(pack(44,33,0,192,96,0,0,0))
            for addr,name in ((58,'left'),(57,'right')):
                dev=dt/'devices'/f'12-{addr:04x}'
                dev.mkdir()
                amp=dt/'bus'/name
                (amp/'reg').write_bytes(pack(addr))
                (amp/'phandle').write_bytes(pack(addr))
                (dev/'of_node').symlink_to(amp)
                (dev/'driver').mkdir()
            self.assertFalse(check()['route_matches_candidate'])
            (dt/'card/codec/sound-dai').write_bytes(pack(58,57))
            r=check()
            self.assertTrue(r['nco1'] and r['shim44'] and r['route_matches_candidate'])
            self.assertEqual(r['amp_bound'],2)
            self.assertTrue(r['protection_requested'])
            self.assertEqual(r['max98728_bound'],0)
            driver=dt/'devices/12-003a/driver'
            driver.rmdir()
            (dt/'max98728').mkdir()
            driver.symlink_to(dt/'max98728')
            self.assertEqual(check()['max98728_bound'],1)
            node=driver.parent/'of_node'
            node.unlink()
            node.symlink_to(dt/'other-bus')
            self.assertEqual(check()['max98728_bound'],0)
            node.unlink()
            node.symlink_to(dt/'bus/left')
            (dt/'devices/12-0039/driver').rmdir()
            (dt/'sio/apple,dma-configs').write_bytes(pack(44,33,0,384,204,0,0,0))
            self.assertFalse(check()['shim44'])
            self.assertEqual(check()['amp_bound'],1)
            other=pack(44,34,0,192,96,0,0,0)
            expected=pack(44,33,0,192,96,0,0,0)
            (dt/'sio/apple,dma-configs').write_bytes(other+expected)
            self.assertFalse(check()['shim44'])
            (dt/'sio/apple,dma-configs').write_bytes(expected+other)
            self.assertTrue(check()['shim44'])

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
