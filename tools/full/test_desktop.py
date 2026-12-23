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
        self.assertEqual(desktop.describe(dict(data,compositor='direct')),0)
        self.assertIn('直接显示窗口',str(output.call_args_list))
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

    @patch('desktop.subprocess.run')
    def test_direct_login_preserved(self,command):
        command.side_effect=[CompletedProcess([],0,x.encode()) for x in
                             [json.dumps(MEDIA),ACTIVE,'null','A12',ACTIVE,json.dumps(LINKS),'direct',ACTIVE]]
        self.assertEqual(desktop.inspect(['ssh'],True)['compositor'],'direct')
        self.assertEqual(command.call_count,8)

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

    @patch('desktop.preflight')
    @patch('desktop.connect_desktop',return_value=['ssh'])
    @patch('desktop.subprocess.run',return_value=CompletedProcess([],0,b'{}'))
    @patch('builtins.print')
    def test_read_only(self,output,command,connect,preflight):
        self.assertEqual(desktop.main('host-status'),0)
        connect.assert_called_once_with(False)
        self.assertEqual(command.call_count,1)
        self.assertEqual(command.call_args.args[0],['ssh','python3 -B - --once'])

    @patch('desktop.delayed_usb_client',return_value=False)
    @patch('desktop.password_bytes')
    @patch('desktop.try_wifi')
    @patch('desktop.subprocess.run')
    def test_host_requires_wireless(self,command,wifi,password,delayed):
        wifi.return_value=None
        with self.assertRaises(SystemExit):desktop.enable_usb_host()
        command.assert_not_called()
        wifi.return_value=['ssh']
        command.return_value=CompletedProcess([],1)
        with self.assertRaises(SystemExit):desktop.enable_usb_host()
        password.assert_not_called()
        delayed.assert_not_called()

    @patch('desktop.delayed_usb_client',return_value=False)
    @patch('desktop.try_wifi',return_value=['ssh','wifi'])
    @patch('builtins.print')
    @patch('desktop.password_bytes',return_value=b'x\n')
    @patch('desktop.subprocess.run')
    def test_host_already_and_switch(self,command,password,output,wifi,delayed):
        def ok(**data):return CompletedProcess([],0,json.dumps(data).encode())
        enabled=CompletedProcess([],0,b'okay')
        host=ok(status='role=host dwc2_bound=0 hosts=11',hosts=2,ports=['not attached']*2,
                downstream=0,interfaces=[],accessory_request='unknown')
        command.side_effect=[ok(),enabled,host]
        desktop.enable_usb_host()
        password.assert_not_called()
        self.assertIn('未测电压',str(output.call_args_list))
        command.side_effect=[ok(),enabled,ok(status='unavailable'),ok(),ok(status='role=device'),ok(),host]
        desktop.enable_usb_host()
        for call in command.call_args_list:
            self.assertEqual(call.args[0][:2],['ssh','wifi'])
            self.assertNotIn('rLD6',call.args[0][-1])
        command.side_effect=[ok(),enabled,ok(status='role=host dwc2_bound=0 hosts=10',hosts=1)]
        with self.assertRaises(SystemExit):desktop.enable_usb_host()
        password.assert_called_once()
        delayed.assert_called()

    @patch('desktop.delayed_usb_client',return_value=True)
    @patch('desktop.try_wifi',return_value=['ssh','wifi'])
    @patch('desktop.subprocess.run')
    def test_delayed_host_uses_client_path(self,command,wifi,delayed):
        command.side_effect=[CompletedProcess([],0),CompletedProcess([],0,b'disabled'),CompletedProcess([],0)]
        desktop.enable_usb_host()
        self.assertEqual(command.call_args_list[0].args[0][:2],['ssh','wifi'])
        self.assertEqual(command.call_args_list[2].args[0][:2],['/usr/bin/python3','-Bu'])
        self.assertTrue(str(command.call_args_list[2].args[0][2]).endswith('usb-client-host.py'))
        delayed.assert_called_once()

    @patch('desktop.enable_displaylink')
    @patch('desktop.enable_usb_host')
    @patch('desktop.inspect',return_value=dict(media=MEDIA,links=LINKS,foreground=True,gl='A12',compositor='direct'))
    @patch('desktop.connect_desktop',return_value=['ssh'])
    @patch('desktop.preflight')
    @patch('builtins.print')
    def test_online_enables_host_then_displaylink(self,output,preflight,connect,inspect,host,display):
        desktop.main('online')
        host.assert_called_once_with()
        display.assert_called_once_with()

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
