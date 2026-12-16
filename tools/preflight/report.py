"""Read-only macOS inventory. No serials, raw logs or network probes."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import plistlib
import re
from shutil import which
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'build/pre/reports'
TARGET = '172.16.42.1'

def run(*cmd, timeout=15):
    return subprocess.check_output(cmd, cwd=ROOT, stderr=subprocess.DEVNULL,
                                   timeout=timeout, stdin=subprocess.DEVNULL)

def walk(nodes):
    for node in nodes:
        yield node
        yield from walk(node.get('IORegistryEntryChildren', []))

def inventory(tree, service, route, interfaces):
    devices = [n for n in walk(tree) if 'idVendor' in n and 'idProduct' in n
               and 'bInterfaceNumber' not in n]
    def diagnostic(n):
        return (n.get('idVendor'), n.get('idProduct'), n.get('USB Product Name')) == (
            0x05ac, 0x4142, 'J210-diagnostic')
    count = sum(map(diagnostic, devices))
    matches = [d for d in service if diagnostic(d)]
    names = {n.get('BSD Name') for dev in matches for n in walk([dev])
             if re.fullmatch('en[0-9]+', str(n.get('BSD Name')))}
    path = re.search(r'^\s*interface:\s*(en[0-9]+)\s*$', route, re.M)
    if count != 1 or len(matches) != 1:
        state = 'WAIT_USB_IDENTITY'
    elif len(names) != 1 or not path or path[1] not in names:
        state = 'BLOCK_ROUTE'
    else:
        block = re.search(r'^'+path[1]+r':.*(?:\n[ \t].*)*',interfaces,re.M)
        state = 'USB_ROUTE_ONLY' if block and re.search(
            r'\binet 172\.16\.42\.2 netmask 0xfffffffc\b',block[0]) else 'BLOCK_ADDRESS'
    return dict(devices=len(devices), raspberry_vendor=sum(
        n.get('idVendor') == 0x2e8a for n in devices), diagnostic=count, route=state)

def snapshot():
    def read(*args):
        data = run('/usr/sbin/ioreg','-a',*args)
        obj = plistlib.loads(data) if data else []
        return [obj] if isinstance(obj,dict) else obj
    try:
        tree = read('-l','-p','IOUSB')
        if not tree:
            return {'route':'USB_INVENTORY_UNAVAILABLE'}
        service = read('-r','-c','IOUSBHostDevice')
        try:
            route = run('/sbin/route','-n','get',TARGET).decode()
        except subprocess.CalledProcessError:
            route = ''
        return inventory(tree,service,route,run('/sbin/ifconfig','-a').decode())
    except (OSError, ValueError, plistlib.InvalidFileException, subprocess.SubprocessError):
        return {'route':'INVENTORY_ERROR'}

def validate():
    checks = {
        'kernel_dtb_modules':['/usr/bin/python3','tools/arm64-lab/status.py'],
        'source_audit':['node','tools/j210-recovery/audit.mjs'],
        'candidate_vm':['/usr/bin/python3','tools/j210-recovery/verify.py'],
        'ssh_loopback':['/usr/bin/python3','../../tools/arm64-lab/run.py','lab']}
    results = {}
    for name, cmd in checks.items():
        try:
            subprocess.run(cmd, cwd=ROOT/'build/v031' if name=='ssh_loopback' else ROOT,
                           check=True,timeout=80,stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            results[name]='PASS'
        except (OSError, subprocess.SubprocessError):
            results[name]='FAIL'
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true',help='also run offline build checks and VMs')
    parser.add_argument('--seconds',type=int,default=0,choices=range(301),metavar='0..300')
    args=parser.parse_args()
    checks=validate() if args.verify else {}
    report=dict(utc=datetime.now(timezone.utc).isoformat(),native_ssh='UNTESTED',
                tools={k:bool(which(k)) for k in ['cmake','ninja','picotool','arm-none-eabi-gcc']},
                checks=checks,changes=[])
    start=time.monotonic()
    last=None
    while True:
        data=snapshot()
        if data!=last:
            event=dict(seconds=round(time.monotonic()-start,2),**data)
            report['changes'].append(event)
            print(event,flush=True)
            last=data
        if time.monotonic()-start>=args.seconds:
            break
        time.sleep(1)
    OUT.mkdir(parents=True,exist_ok=True)
    f=OUT/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
    f.write_text(json.dumps(report,indent=2)+'\n')
    print(report['tools'],checks,f.relative_to(ROOT))
    return int('FAIL' in checks.values() or any(e['route'] in (
        'USB_INVENTORY_UNAVAILABLE','INVENTORY_ERROR') for e in report['changes']))

if __name__=='__main__':
    raise SystemExit(main())
