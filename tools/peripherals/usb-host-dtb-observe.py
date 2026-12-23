"""Read-only J210 USB Host DTB observation. No role, power or driver writes."""
import json
from pathlib import Path
import re
import sys


def val(path):
    try:
        return path.read_text().strip()
    except OSError:
        return 'unavailable'


def snapshot(root=Path('/'), sysfs=Path('/sys')):
    dt = root / 'sys/firmware/devicetree/base/soc/bus@239000000'
    def status(name):
        node = dt / name / 'status'
        if not node.is_file():
            return 'missing'
        return node.read_bytes().split(b'\0', 1)[0].decode()
    devices = sysfs / 'bus/usb/devices'
    hosts = [n for n in ('239200000', '239300000') if any(
        (p / 'driver').is_symlink() for p in (sysfs / 'bus/platform/devices').glob(n + '.*'))]
    def local(item):
        return any(p.name.startswith(('239200000.', '239300000.')) for p in item.resolve().parents)
    downstream = sum(1 for p in devices.glob('*') if re.fullmatch(r'\d+-\d+(?:\.\d+)*', p.name)
                     and local(p) and (p / 'bDeviceClass').is_file())
    ports = sorted(val(p) for p in devices.glob('*-0:1.0/usb*-port*/state') if local(p))
    gadget = [val(p) for p in (sysfs / 'class/udc').glob('*/state')]
    dwc2 = any((p / 'driver').is_symlink() for p in (sysfs / 'bus/platform/devices').glob('239100000.*'))
    return dict(
        ehci=status('ehci@239200000'),
        ohci=status('ohci@239300000'),
        usbdev=status('usbdev@239100000'),
        hosts=len(hosts),
        ports=ports,
        downstream=downstream,
        gadget=gadget,
        dwc2_bound=int(dwc2),
        buses=sorted(p.name for p in devices.glob('usb*')),
    )


if __name__ == '__main__':
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise SystemExit('J210 required')
    if sys.argv[1:] not in ([], ['--once']):
        raise SystemExit('expected --once or no arguments')
    print(json.dumps(snapshot(), sort_keys=True))
