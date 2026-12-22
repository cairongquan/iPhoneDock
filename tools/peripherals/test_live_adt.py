from pathlib import Path
import runpy
import struct
import unittest

classify=runpy.run_path(str(Path(__file__).with_name('live-adt.py')))['classify']


def fixture(data):
    def node(name,children=b'',**extra):
        props={'name':name,**extra}
        return struct.pack('<II',len(props),int(bool(children)))+b''.join(
            struct.pack('<32sI',k.encode(),len(v))+v+b'\0'*(-len(v)%4)
            for k,v in props.items())+children
    amp=node(b'audio-speaker-cn-left',compatible=b'audio-control,max98728',
             **{'speaker-calib':data})
    return node(b'device-tree',node(b'arm-io',node(b'i2c2',amp)))


class LiveAdt(unittest.TestCase):
    def test_classifications(self):
        for data,label in [(bytes(36),'zero-filled'),(bytes(35),'missing-or-invalid'),
                           (b'syscfg/SpCl','reference'),(bytes(35)+b'x','unverified-nonzero')]:
            self.assertEqual(classify(fixture(data)),label)

    def test_truncation(self):
        with self.assertRaises(ValueError):
            classify(fixture(bytes(36))[:-1])


if __name__=='__main__':unittest.main()
