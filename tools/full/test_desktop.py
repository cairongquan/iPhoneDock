import json
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess
import desktop

ACTIVE='Type=x11\nClass=user\nDisplay=:0\nActive=yes\nLockedHint=no'
MEDIA=dict(unsafe_cmdline=False,unsafe_module='unloaded',max98728_bound=0)
LINKS=dict(launchers=11,empty=0,missing=0,unresolved=0)


class Desktop(unittest.TestCase):
    @patch('builtins.print')
    def test_desktop_only(self,output):
        data=dict(media=MEDIA,links=LINKS,foreground=True,gl='A12',compositor='xpresent')
        self.assertEqual(desktop.describe(data),0)
        self.assertIn('桌面配置为 XPresent',str(output.call_args_list))
        self.assertIn('内放未就绪',str(output.call_args_list))
        self.assertEqual(desktop.describe(dict(data,xfwm='low-latency')),0)
        self.assertIn('可能撕裂',str(output.call_args_list))
        for change in [dict(foreground=False),dict(gl='fallback'),dict(compositor='unconfirmed'),
                       dict(links=dict(LINKS,empty=1)),dict(links=dict(LINKS,launchers=0)),
                       dict(media=dict(MEDIA,unsafe_cmdline=True)),dict(media=dict(MEDIA,unsafe_module='on'))]:
            self.assertEqual(desktop.describe(dict(data,**change)),3)

    @patch('desktop.subprocess.run')
    def test_locked(self,command):
        command.side_effect=[CompletedProcess([],0,x.encode()) for x in
                             [json.dumps(MEDIA),ACTIVE.replace('no','yes')]]
        self.assertFalse(desktop.inspect(['ssh'],False)['foreground'])
        self.assertEqual(command.call_count,2)

    def test_wifi_target_rejects_junk(self):
        from pathlib import Path
        import tempfile
        old=desktop.WIFI
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'wifi-target'
                desktop.WIFI=path
                self.assertIsNone(desktop.wifi_target())
                path.write_text('192.0.2.8\n')
                self.assertEqual(desktop.wifi_target(),'192.0.2.8')
                path.write_text('tablet@192.0.2.8\n')
                self.assertIsNone(desktop.wifi_target())
                path.write_text('192.0.2.8 extra\n')
                self.assertIsNone(desktop.wifi_target())
        finally:
            desktop.WIFI=old

    @patch('builtins.print')
    @patch('desktop.password_bytes',return_value=b'x\n')
    @patch('desktop.subprocess.run')
    def test_host_already(self,command,password,output):
        command.side_effect=[
            CompletedProcess([],0),
            CompletedProcess([],0,b'role=host dwc2_bound=0 hosts=11\n'),
        ]
        desktop.enable_usb_host(['ssh'])
        self.assertIn('已是 host',str(output.call_args_list))
        self.assertEqual(command.call_count,2)

    @patch('desktop.time.sleep')
    @patch('desktop.subprocess.run')
    def test_cold_login(self,command,sleep):
        command.side_effect=[CompletedProcess([],0,x.encode()) for x in
                [json.dumps(MEDIA),'',ACTIVE,'null','A12',ACTIVE,json.dumps(LINKS),'xpresent',ACTIVE,'glx-upload',ACTIVE]]
        info=desktop.inspect(['ssh'],True)
        self.assertTrue(info['foreground'])
        self.assertEqual(info['xfwm'],'glx-upload')
        self.assertEqual(command.call_args_list[-2].args[0][-1],'sh -s -- boot')
        self.assertEqual(info['gl'],'A12')
        sleep.assert_called_once_with(2)


if __name__=='__main__':
    unittest.main()
