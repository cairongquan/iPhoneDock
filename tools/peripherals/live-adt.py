"""Read J210 boot ADT locally on the tablet. Only emit classifications."""
from pathlib import Path
import struct


def classify(raw):
    offset=0
    found=[]
    def visit(parent,depth):
        nonlocal offset
        if depth>64 or offset+8>len(raw):
            raise ValueError('invalid tree')
        count,children=struct.unpack_from('<II',raw,offset)
        offset+=8
        props={}
        for _ in range(count):
            if offset+36>len(raw): raise ValueError('short header')
            key,n=struct.unpack_from('<32sI',raw,offset)
            key=key.rstrip(b'\0')
            n &= 0xffffff
            offset+=36
            if key in props or offset+n>len(raw): raise ValueError('invalid property')
            props[key]=raw[offset:offset+n]
            offset+=(n+3)&~3
        path=parent+b'/'+props[b'name'].rstrip(b'\0')
        if path.endswith(b'/arm-io/i2c2/audio-speaker-cn-left'):
            if props[b'compatible'].rstrip(b'\0')!=b'audio-control,max98728':
                raise ValueError('unexpected amp')
            data=props.get(b'speaker-calib',b'')
            found.append('reference' if data.startswith(b'syscfg/') else
                         'missing-or-invalid' if len(data)!=36 else
                         'unverified-nonzero' if any(data) else 'zero-filled')
        for _ in range(children): visit(path,depth+1)
    visit(b'',0)
    if len(found)!=1: raise ValueError('expected one primary amp')
    return found[0]


if __name__=='__main__':
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise SystemExit('J210 required')
    if Path('/sys/class/mtd/mtd1/name').read_text().strip()!='adt':
        raise SystemExit('expected ADT')
    print('MAX98728 calibration:',classify(Path('/dev/mtd1ro').read_bytes()))
