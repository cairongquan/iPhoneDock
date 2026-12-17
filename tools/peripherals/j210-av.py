"""Audit only. Do not print speaker coefficients or install board firmware."""
import hashlib
from pathlib import Path
import runpy
import struct
import sys

board = runpy.run_path(str(Path(__file__).with_name('j210-board.py')))
nodes = board['load'](Path.home()/'Library/Caches/orchard/files'/('sha256-'+board['PIN']))
word = board['word']
for side in ('left','right'):
    amp = nodes['i2c2/audio-speaker-cn-'+side]
    print(side,amp['compatible'].rstrip(b'\0').decode(),hex(word(amp['reg'])))
    if side=='left':
        print('config bytes',len(amp['speaker-config']),'calibration bytes',len(amp['speaker-calib']),
              'protection bytes',len(amp['speaker-protection']),'reset GPIO',board['gpio'](amp['function-reset']))
print('speaker data nodes',sorted(k for k in nodes if k.startswith('mca') and 'audio-speaker' in k))
aop=nodes['aop/iop-aop-nub']
accel=nodes['aop/iop-aop-nub/accel']
print('AOP',aop['firmware-name'].rstrip(b'\0').decode(),hex(word(aop['aop-memory-alignment'])),
      'orientation source',accel['accel-orientation'].rstrip(b'\0').decode())
if len(sys.argv)>1:
    raw=Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest()!='e0369acfc958bf4e4f9f044d7d6627b0409ded7e23c92156cfb63ecd87c57d72':
        raise SystemExit('wrong AOP container')
    if raw[7:11]!=b'IM4P' or raw[13:17]!=b'aopf' or raw[20:22]!=b'\x04\x83':
        raise SystemExit('unexpected container')
    image=raw[25:]
    if len(image)!=int.from_bytes(raw[22:25],'big') or struct.unpack_from('<II',image)!=(0xfeedfacf,0x100000c):
        raise SystemExit('expected ARM64 Mach-O')
    print('AOP payload',len(image),hashlib.sha256(image).hexdigest())
