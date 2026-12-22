"""Read only whitelisted board properties from Apple's stock J210 22G100 ADT on macOS."""
import ctypes as c
import hashlib
import json
from pathlib import Path
import struct
import sys

PIN = 'e48c5e9bb9200ec7dfa8b41090518f5fb1436d6aaaac39c09a581299f56deee0'

def load(path):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != PIN:
        raise ValueError('expected stock DeviceTree.j210ap.im4p from 22G100')
    payload = blob[blob.index(b'bvx2'):]
    buf = c.create_string_buffer(2_000_000)
    decode = c.CDLL('/usr/lib/libcompression.dylib').compression_decode_buffer
    decode.restype = c.c_size_t
    decode.argtypes = [c.c_void_p,c.c_size_t,c.c_char_p,c.c_size_t,c.c_void_p,c.c_int]
    n = decode(buf,len(buf),payload,len(payload),None,0x801)
    if not 0 < n < len(buf):
        raise ValueError('LZFSE decode failed')
    raw = buf.raw[:n]
    nodes = {}
    pos = 0
    def node(parent):
        nonlocal pos
        count, children = struct.unpack_from('<II',raw,pos)
        pos += 8
        props = {}
        for _ in range(count):
            key, length = struct.unpack_from('<32sI',raw,pos)
            length &= 0xffffff
            pos += 36
            props[key.rstrip(b'\0').decode()] = raw[pos:pos+length]
            pos += (length+3) & ~3
        name = parent + '/' + props['name'].rstrip(b'\0').decode()
        nodes[name] = props
        for _ in range(children):
            node(name)
    node('')
    nodes['/device-tree/arm-io/@dock'] = nodes['/device-tree/dock']
    nodes['/device-tree/arm-io/@amfm'] = nodes['/device-tree/amfm']
    return {k[len('/device-tree/arm-io/'):]:v for k,v in nodes.items()
            if k.startswith('/device-tree/arm-io/')}

def word(raw):
    return struct.unpack_from('<I',raw)[0]

def gpio(data):
    if data[4:8] != b'OIPG':
        raise ValueError('unexpected GPIO format')
    return word(data[8:])

def wireless(nodes):
    bridge = 'apcie/pci-bridge2'
    port = nodes[bridge]
    wifi = nodes[bridge+'/wlan']
    bt = nodes[bridge+'/bluetooth-pcie']
    mapper = nodes['dart-apcie2/mapper-apcie2']
    if not wifi['iommu-parent'] == bt['iommu-parent'] == mapper['AAPL,phandle']:
        raise ValueError('unexpected IOMMU topology')
    control = nodes['@amfm']['function-pcie_port_control']
    power = nodes['@amfm']['function-reg_on']
    expected = nodes['apcie']['AAPL,phandle'] + b'CtrP' + port['AAPL,phandle']
    pmu = nodes['smc/iop-smc-nub/smc-pmu']['AAPL,phandle']
    if 'amfm-managed-port-control' not in nodes['wlan'] or control != expected:
        raise ValueError('WLAN port management not verified')
    if power != pmu + b'4WKp31Pg' + bytes(4):
        raise ValueError('unexpected SMC REG_ON function')
    return dict(reg_on_smc_gpio=int(power[8:10][::-1], 16), port=word(port['apcie-port']),max_link=word(port['maximum-link-speed']),
                compatible=wifi['compatible'].split(b'\0')[0].decode(),
                board=nodes['wlan']['module-instance'].rstrip(b'\0').decode(),
                mapper='dart-apcie2',mapper_reg=word(mapper['reg']),
                perst=gpio(port['function-perst']),
                clkreq=gpio(port['function-clkreq']),wake=gpio(port['function-device_wake']))

if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Library/Caches/orchard/files'/('sha256-'+PIN)
    print(json.dumps(wireless(load(path)), sort_keys=True))
