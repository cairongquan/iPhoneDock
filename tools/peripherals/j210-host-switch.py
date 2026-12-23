"""Switch J210 USB role through the loaded runtime module. No SMC writes."""
from pathlib import Path
import argparse
import subprocess
import time

GADGET_UDC = Path('/sys/kernel/config/usb_gadget/orchard-system/UDC')
DWC2_UNBIND = Path('/sys/bus/platform/drivers/dwc2/unbind')
DWC2_BIND = Path('/sys/bus/platform/drivers/dwc2/bind')
USBDEV = '239100000.usbdev'
ROLE = Path('/sys/kernel/j210_usb_host/role')
STATUS = Path('/sys/kernel/j210_usb_host/status')


def write(path, value):
    path.write_text(value)


def observe():
    usb = sorted(p.name for p in Path('/sys/bus/usb/devices').glob('*') if ':' not in p.name)
    hosts = [n for n in ('239200000.ehci', '239300000.ohci', '239200000.usb', '239300000.usb')
             if (Path('/sys/bus/platform/devices')/n).exists()]
    print(STATUS.read_text().strip() if STATUS.exists() else 'module-not-loaded')
    print('usb_devices', usb)
    print('host_nodes', hosts)
    print('udc', Path('/sys/class/udc/239100000.usbdev/state').read_text().strip()
          if Path('/sys/class/udc/239100000.usbdev/state').exists() else 'unbound')


def host():
    if GADGET_UDC.exists() and GADGET_UDC.read_text().strip():
        write(GADGET_UDC, '\n')
        time.sleep(0.2)
    if Path('/sys/bus/platform/devices/239100000.usbdev/driver').exists():
        write(DWC2_UNBIND, USBDEV)
        time.sleep(0.2)
    try:
        write(ROLE, 'host\n')
    except OSError as exc:
        print('host-switch-failed', exc)
        time.sleep(0.5)
        observe()
        raise
    time.sleep(2)
    observe()


def device():
    if ROLE.exists() and ROLE.read_text().strip() == 'host':
        write(ROLE, 'device\n')
        time.sleep(0.5)
    if not Path('/sys/bus/platform/devices/239100000.usbdev/driver').exists():
        write(DWC2_BIND, USBDEV)
        time.sleep(0.5)
    if GADGET_UDC.exists():
        write(GADGET_UDC, USBDEV + '\n')
        time.sleep(0.5)
    observe()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('status', 'host', 'device'))
    args = parser.parse_args()
    if Path('/proc/device-tree/compatible').read_bytes().split(b'\0')[0] != b'apple,j210':
        raise SystemExit('J210 required')
    if args.action == 'status':
        observe()
        return
    if not ROLE.exists():
        raise SystemExit('j210_usb_host module is not loaded')
    {'host': host, 'device': device}[args.action]()


if __name__ == '__main__':
    main()
