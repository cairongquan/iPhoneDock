"""Offline MAX98728 audit. Never print calibration, enable amps or install firmware."""
from pathlib import Path
import hashlib
import runpy
import struct
import sys

board = runpy.run_path(str(Path(__file__).with_name('j210-board.py')))
PIN_ADT = board['PIN']
PIN_KC = '9fc86d0adf764582c3e798ff0a3ff9c3b78c9194934e13e73ef17810bda35b37'
KC_DEFAULT = Path('diagnostics/j210-install/speaker-fw/kernelcache.release.ipad11')


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def cells(data):
    return struct.unpack('<%dI' % (len(data) // 4), data)


def decode_lzfse(blob):
    import ctypes
    payload = blob[blob.index(b'bvx2'):]
    buf = ctypes.create_string_buffer(80_000_000)
    decode = ctypes.CDLL('/usr/lib/libcompression.dylib').compression_decode_buffer
    decode.restype = ctypes.c_size_t
    decode.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t,
                       ctypes.c_void_p, ctypes.c_int]
    n = decode(buf, len(buf), payload, len(payload), None, 0x801)
    require(0 < n < len(buf), 'kernelcache LZFSE decode failed')
    return buf.raw[:n]


def fileset_has(raw, name):
    require(raw[:4] == b'\xcf\xfa\xed\xfe', 'decoded kernelcache is not Mach-O')
    ncmds = struct.unpack_from('<I', raw, 16)[0]
    off = 32
    found = False
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', raw, off)
        if cmd == 0x80000035:
            entry_off = struct.unpack_from('<I', raw, off + 24)[0]
            ident = raw[off + entry_off:off + cmdsize].split(b'\0', 1)[0].decode()
            if ident == name:
                found = True
        off += cmdsize
    return found


def audit_adt(nodes):
    left, right = [nodes['i2c2/audio-speaker-cn-' + side] for side in ('left', 'right')]
    data = nodes['mca1/mca1a/audio-speaker-cn-left']
    require(left['compatible'].rstrip(b'\0') == b'audio-control,max98728', 'left compatible')
    require(right['compatible'].rstrip(b'\0') == b'audio-control-secondary,max98728', 'right compatible')
    require(data['compatible'].rstrip(b'\0') == b'audio-data,max98728', 'data compatible')
    require([cells(amp['reg'])[0] for amp in (left, right)] == [0x3a, 0x39], 'I2C addresses')
    require(left['speaker1'] == right['AAPL,phandle'], 'pair')
    sizes = {'tdm-config': 12, 'speaker-calib': 29, 'speaker-protection': 4,
             'speaker-config': 40, 'speaker-eq': 12, 'bde-config': 64, 'path-config': 16}
    require(all(len(left[k]) == v and k not in right for k, v in sizes.items()), 'paired metadata')
    require(cells(left['speaker-protection']) == (1,), 'speaker-protection')
    require(left['speaker-eq'].rstrip(b'\0') == b'syscfg/SpEQ', 'SpEQ')
    require(left['speaker-calib'] == b'syscfg/SpCl/0x24,zeroes/0x24\0', 'calibration source reference')
    require(left['enable-glitch-filter'] == b'', 'empty glitch filter')
    tdm = list(left['tdm-config'])
    require(tdm[0] == 4 and tdm[8] == 4, 'tdm-config slot candidate')
    cfg = left['speaker-config']
    require(len(cfg) == 40 and cfg[18] == 0 and cfg[38] == 1, 'per-amp slot bytes')
    diffs = [i for i in range(20) if cfg[i] != cfg[20 + i]]
    require(diffs == [11, 14, 18, 19], 'left/right speaker-config diffs')
    reset = left['function-reset']
    require(reset[4:8] == b'OIPG' and cells(reset)[2] == 207, 'reset GPIO 207')
    require(cells(reset)[3] == 0x10001, 'reset flags match touch ACTIVE_LOW convention')
    codec = nodes['i2c3/audio-codec']['function-reset']
    require(cells(codec)[3] == 1, 'codec reset flags differ')
    touch = nodes['spi3/multi-touch']['function-reset']
    require(cells(touch)[3] == 0x10001, 'touch reset flags')
    require(cells(left['interrupts']) == (209, 1), 'IRQ 209')
    require(cells(data['reg'])[5:7] == (3, 15), 'audio-data slot/width candidates')
    require(cells(nodes['mca1/mca1a']['mclk-config']) == (1, 0xffffffff), 'mclk-config')
    print('Calibration property is a syscfg source reference, not decoded calibration coefficients.')
    print('ADT: MAX98728 0x3a/0x39, tdm-config[0]=4, speaker-config slot bytes 0/1.')
    print('ADT: speaker-protection=1, SpCl reference 29 bytes, requested payload 36 bytes, reset GPIO 207 flags 0x10001.')
    print('ADT: audio-data fields 3 and 15 are candidates only. BCLK is not recorded.')


def audit_kernelcache(path):
    blob = path.read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    require(digest == PIN_KC, 'unexpected kernelcache hash')
    require(blob[8:12] == b'IM4P' and blob[14:18] == b'krnl', 'IM4P krnl')
    raw = decode_lzfse(blob)
    require(fileset_has(raw, 'com.apple.driver.AppleMAX98728Amp'), 'AppleMAX98728Amp missing')
    for needle in (b'AppleMAX98728Amp', b'tdm-config', b'speaker-config', b'speaker-calib',
                   b'bde-config', b'path-config', b'enable-glitch-filter'):
        require(needle in raw, 'missing kext string ' + needle.decode())
    print('Kernelcache: AppleMAX98728Amp present. Firmware stays in ignored diagnostics.')
    print('Kext evidence: 16-bit I2C register addresses, 8-bit values, 20-byte speaker-config.')
    print('Kext evidence: slot mask uses speaker-config byte 18. Protection path is not in Linux.')


def main():
    adt = Path.home() / 'Library/Caches/orchard/files' / ('sha256-' + PIN_ADT)
    nodes = board['load'](adt)
    audit_adt(nodes)
    kc = Path(sys.argv[1]) if len(sys.argv) > 1 else KC_DEFAULT
    if kc.is_file():
        audit_kernelcache(kc)
    else:
        print('Local kernelcache absent. ADT checks only. Do not download firmware into git.')
    print('Linux has no MAX98728 driver. Keep I2C2, amps and sound card disabled.')
    print('Do not set unsafe_speakers. Playback remains blocked until protection exists.')


if __name__ == '__main__':
    main()
