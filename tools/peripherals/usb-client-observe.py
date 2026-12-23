"""Read-only J210 client-select boot observation. No role, power or driver writes."""
import json
from pathlib import Path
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
        if not (dt / name).exists():
            return 'missing'
        if not node.is_file():
            return 'okay'
        return node.read_bytes().split(b'\0', 1)[0].decode()

    hosts = [n for n in ('239200000', '239300000') if any(
        (p / 'driver').is_symlink() for p in (sysfs / 'bus/platform/devices').glob(n + '.*'))]
    dwc2 = any((p / 'driver').is_symlink() for p in (sysfs / 'bus/platform/devices').glob('239100000.*'))
    client = val(sysfs / 'devices/platform/soc/239000000.bus/client')
    if client == 'unavailable':
        client = val(sysfs / 'devices/platform/239000000.bus/client')
    return dict(
        ehci=status('ehci@239200000'),
        ohci=status('ohci@239300000'),
        usbdev=status('usbdev@239100000'),
        hosts=len(hosts),
        dwc2_bound=int(dwc2),
        client=client,
        release=val(root / 'proc/sys/kernel/osrelease'),
    )


if __name__ == '__main__':
    print(json.dumps(snapshot(), sort_keys=True))
    sys.exit(0)
