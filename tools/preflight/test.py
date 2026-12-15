import base64
import sys
from pathlib import Path
import unittest
import json
from report import inventory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'j210-recovery'))
from public import public

class Checks(unittest.TestCase):
    dev={'idVendor':0x05ac,'idProduct':0x4142,'USB Product Name':'J210-diagnostic',
         'USB Serial Number':'PRIVATE', 'IORegistryEntryChildren':[{'BSD Name':'en7'}]}
    nic='en7: flags\n\tinet 172.16.42.2 netmask 0xfffffffc\n'
    def test_route(self):
        def state(devices,route='interface: en7',nic=self.nic):
            return inventory(devices,devices,route,nic)['route']
        self.assertEqual(state([]),'WAIT_USB_IDENTITY')
        self.assertEqual(state([self.dev]*2),'WAIT_USB_IDENTITY')
        self.assertEqual(state([self.dev],'interface: en0'),'BLOCK_ROUTE')
        self.assertEqual(state([self.dev],nic='en7: flags\n'+self.nic.replace('en7','en0')),'BLOCK_ADDRESS')
        self.assertEqual(state([self.dev]),'USB_ROUTE_ONLY')
    def test_privacy(self):
        report=inventory([self.dev,{'idVendor':0x2e8a,'idProduct':1}],[],'','')
        self.assertEqual(report['raspberry_vendor'],1)
        self.assertNotIn('PRIVATE',json.dumps(report))
    def test_keys(self):
        k=b'ssh-ed25519 '+base64.b64encode(b'\0\0\0\x0bssh-ed25519\0\0\0\x20'+bytes(range(32)))
        self.assertEqual(public(k+b' user@host'),k+b'\n')
        for data in (b'',b'ssh-ed25519 !!!',k+b'\n'+k,b'option '+k,b'PRIVATE KEY'):
            with self.assertRaises(ValueError):
                public(data)

if __name__=='__main__':
    unittest.main()
