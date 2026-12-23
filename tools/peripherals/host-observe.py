"""Observe J210 USB topology. Never change power, bind drivers or read device IDs."""
import json
from pathlib import Path
import time
import re
import sys

def classify(status_before,status_after,prefix):
    # Orchard apple_tristar_accessory.c eb97d1fc1061. Caller supplies the two
    # class bytes of an already validated IDBus reply, never the full identity.
    if not 0<=status_before<=255 or status_before!=status_after or not status_before&128:
        return 'unstable-or-absent'
    return {b'\x11\xf0':'camera-usb2',b'\x18\xfe':'camera-usb3'}.get(prefix,'unknown')

def snapshot(root=Path('/sys')):
    def val(path):
        try:return path.read_text().strip()
        except OSError:return 'unavailable'
    devices=root/'bus/usb/devices'
    hosts=[n for n in ('239200000','239300000') if any(
        (p/'driver').is_symlink() for p in (root/'bus/platform/devices').glob(n+'.*'))]
    def local(item):
        return any(p.name.startswith(('239200000.','239300000.')) for p in item.resolve().parents)
    downstream=sum(1 for p in devices.glob('*') if re.fullmatch(r'\d+-\d+(?:\.\d+)*',p.name)
                   and local(p) and (p/'bDeviceClass').is_file())
    ports=sorted(val(p) for p in devices.glob('*-0:1.0/usb*-port*/state') if local(p))
    control=root/'kernel/j210_acc_pwr/control'
    request=next((x[3:] for x in val(control).split() if x in ('on=1','on=0')), 'unknown')
    status=val(root/'kernel/j210_usb_host/status')
    interfaces=[]
    for item in devices.glob('*:*/bInterfaceClass'):
        if not local(item):
            continue
        cls=val(item)
        if cls in ('03','08'):
            interfaces.append(('hid' if cls=='03' else 'storage',(item.parent/'driver').is_symlink()))
    return dict(status=status,accessory_request=request,ports=ports,downstream=downstream,
                hosts=len(hosts),interfaces=sorted(interfaces),
                role_switches=len(list((root/'class/usb_role').glob('*'))),
                gadget=[val(p) for p in (root/'class/udc').glob('*/state')],
                supplied=[val(p) for p in (root/'class/power_supply').glob('*/online')])

if __name__=='__main__':
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        raise SystemExit('J210 required')
    if sys.argv[1:]==['--once']:
        print(json.dumps(snapshot()))
        sys.exit(0)
    if sys.argv[1:]:raise SystemExit('expected --once or no arguments')
    last=None
    for i in range(181):
        current=snapshot()
        if current!=last or i==180:print(json.dumps(dict(seconds=i/2,**current)),flush=True)
        last=current
        if i<180:time.sleep(.5)
