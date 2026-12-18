"""Root on J210. Verify direct HTTPS over a Wi-Fi interface without using proxies."""
from pathlib import Path
import json
import os
import socket
import ssl
import subprocess
import sys

def check(dev):
    iface = dev.name
    if not (dev / 'phy80211').exists() or not (dev / 'device/vendor').exists():
        return False
    if (dev / 'device/vendor').read_text().strip() != '0x14e4':
        return False
    if not (dev / 'device').resolve().name.startswith('0000:01:00.'):
        return False
    print('Broadcom PCIe wireless interface found')
    if (dev / 'carrier').read_text().strip() != '1':
        raise RuntimeError('not associated')
    info = json.loads(subprocess.check_output(['ip','-j','-4','addr','show','dev',iface]))
    ips = {a['local'] for i in info for a in i['addr_info'] if a['scope']=='global'}
    if not ips:
        raise RuntimeError('no usable IPv4 address')
    print('wireless carrier and IPv4 present')
    host = 'www.debian.org'
    ctx = ssl.create_default_context()
    # Raw sockets ignore proxy environment. SO_BINDTODEVICE prevents USB fallback.
    for _, _, _, _, address in socket.getaddrinfo(host, 443, socket.AF_INET, socket.SOCK_STREAM):
        try:
            with socket.socket() as sock:
                sock.settimeout(9)
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, os.fsencode(iface)+b'\0')
                sock.connect(address)
                if sock.getsockname()[0] not in ips:
                    raise RuntimeError('unexpected source')
                with ctx.wrap_socket(sock, server_hostname=host) as tls:
                    tls.sendall(b'HEAD / HTTP/1.1\r\nHost: www.debian.org\r\nConnection: close\r\n\r\n')
                    with tls.makefile('rb') as response:
                        status = response.readline(256).split()
                        if len(status)>1 and status[1]==b'200':
                            print('PASS direct Wi-Fi HTTPS 200')
                            return True
        except OSError as exc:
            print('HTTPS attempt failed:', type(exc).__name__)
    raise RuntimeError('no verified HTTPS response')

if __name__ == '__main__':
    if b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
        sys.exit('not J210')
    try:
        if not any(check(p) for p in Path('/sys/class/net').iterdir()):
            sys.exit('no internal Broadcom PCIe Wi-Fi interface')
    except (RuntimeError,OSError) as exc:
        sys.exit(str(exc) if isinstance(exc,RuntimeError) else type(exc).__name__)
