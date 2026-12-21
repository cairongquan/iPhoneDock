"""Offline only. Interpret a pinned J210 IIS descriptor. No hardware access."""
from hashlib import sha256
from pathlib import Path
import runpy
import struct
import unittest

# 22G100, offsets into the decoded fileset. No Apple code is copied to git.
KC = '3bbf16da30f7c7bfa9bfb2197ab582369e89de2fd8d233cfdb0c25d8e86a2e5f'
TEXT = (
    (0x1eec7b0,0x7304,'24eea89a8899f66bec087fa440acea9def1d82a94e09014afef693b4650e9eb0'),
    (0x209f5e0,0x296c4,'ab2f870c4926d9e94c39731c7ac5dc9e43f7c32c90d701e709232f09b093f8ce'),
)


def candidate(desc):
    # Only model the clock flags used by the speaker. Do not generalize
    # the divider to fixed MCLK or the other controller branches.
    if len(desc)!=36 or desc[2]&3 or not desc[4]:
        raise ValueError('unsupported IIS layout or clock mode')
    bits=desc[5] or ((max(desc[30],desc[31])+7)&~7)
    frame,sync=struct.unpack_from('<HH',desc,12)
    payload=bits*desc[4]
    frame=frame or payload
    if not bits or frame<payload or not 0<sync<frame:
        raise ValueError('inconsistent IIS frame')
    return dict(slots=desc[4],bits=bits,bclk_per_frame=frame,padding=frame-payload,
                sync=sync,divider=1)


def audit():
    board=runpy.run_path(str(Path(__file__).with_name('j210-board.py')))
    adt=board['load'](Path.home()/'Library/Caches/orchard/files'/('sha256-'+board['PIN']))
    data=adt['mca1/mca1a/audio-speaker-cn-left']
    if data['compatible'].rstrip(b'\0')!=b'audio-data,max98728':
        raise ValueError('unexpected codec')
    raw=Path('diagnostics/j210-install/speaker-fw/kernelcache.decoded').read_bytes()
    if sha256(raw).hexdigest()!=KC or any(sha256(raw[o:o+n]).hexdigest()!=digest
                                        for o,n,digest in TEXT):
        raise ValueError('expected J210 22G100 reference')
    desc=data['reg']
    info=candidate(desc)
    masks=struct.unpack_from('<II',desc,20)
    if info!=dict(slots=8,bits=16,bclk_per_frame=128,padding=0,sync=1,divider=1) or masks!=(3,15):
        raise ValueError('J210 clock hypothesis mismatch')
    print('J210 IIS static candidate only',info,'mask fields',masks)
    print('No clock measurement, power, protection or playback validation.')


class ClockTests(unittest.TestCase):
    def test_layout(self):
        desc=bytearray(36)
        desc[4]=8
        desc[30:32]=bytes([12,16])
        desc[14]=1
        self.assertEqual(candidate(desc)['bclk_per_frame'],128)
        desc[12]=160
        self.assertEqual(candidate(desc)['padding'],32)
        desc[12]=64
        with self.assertRaises(ValueError):
            candidate(desc)
        desc[12]=128
        desc[2]=2
        with self.assertRaises(ValueError):
            candidate(desc)
        with self.assertRaises(ValueError):
            candidate(desc[:-1])


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--test']:
        unittest.main(argv=sys.argv[:1])
    elif len(sys.argv)==1:
        audit()
    else:
        raise SystemExit(2)
