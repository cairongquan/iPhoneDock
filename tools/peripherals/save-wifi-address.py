"""Retain J210's validated local Wi-Fi address without modifying stock firmware."""
from pathlib import Path
import hashlib
import os
import re
import sys
import tempfile

def require(ok, reason):
    if not ok:
        raise SystemExit(reason)

def main():
    require(sys.argv[1:] in (['--save'], ['--check']), 'expected --check or --save')
    require(b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'), 'wrong board')
    dev = Path('/sys/class/net/wlan0/device')
    require(dev.resolve().name == '0000:01:00.0' and (dev/'vendor').read_text().strip() == '0x14e4'
            and (dev/'device').read_text().strip() == '0x4488', 'unexpected device')
    require((dev/'of_node/apple,module-vendor').read_bytes().rstrip(b'\0') == b'm', 'wrong module')
    mac = Path('/sys/class/net/wlan0/address').read_bytes().strip()
    require(re.fullmatch(rb'02(:[0-9a-f]{2}){5}', mac) and mac != b'02:00:00:00:00:00', 'expected validated local address')
    name = 'brcmfmac4377b3-pcie.apple,meekoa-DTCK-m-5.3.txt'
    root = Path('/lib/firmware')
    stock = (root/'brcm'/name).read_bytes()
    require(hashlib.sha256(stock).hexdigest() == 'd697e5f66b3b55b0c45ad7130b116a116cc8dd65182bd8563ac60a6ed5c58f6a', 'unknown original')
    data = stock + b'\nmacaddr=' + mac + b'\n'
    target = root/'updates/brcm'/name
    require(not target.is_symlink(), 'unexpected symlink')
    if target.exists():
        require(target.read_bytes() == data, 'existing override differs')
    elif sys.argv[1] == '--save':
        target.parent.mkdir(mode=0o755, exist_ok=True, parents=True)
        with tempfile.NamedTemporaryFile(dir=target.parent) as tmp:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.link(tmp.name, target)
        os.sync()
        require(target.read_bytes() == data, 'readback mismatch')
    print('J210 validated, stock unchanged, override present:', target.exists())

if __name__ == '__main__':
    main()
