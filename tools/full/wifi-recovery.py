"""Verify a second SSH path to the same J210 without changing network settings."""
import ipaddress
import subprocess
import run


def verify(usb):
    def read(ssh,cmd):
        return subprocess.run(ssh+[cmd],capture_output=True,timeout=8,check=True,text=True).stdout.strip()
    ips=read(usb,"ip -o -4 addr show dev wlan0 scope global | awk '{print $4}'").split()
    if len(ips)!=1:raise RuntimeError('no unique Wi-Fi address')
    addr=ipaddress.IPv4Interface(ips[0]).ip
    if addr.is_loopback or addr.is_multicast or addr.is_unspecified:raise RuntimeError('invalid interface')
    wifi=usb[:-1]+['tablet@'+str(addr)]
    command='grep -aq apple,j210 /proc/device-tree/compatible && cat /proc/sys/kernel/random/boot_id'
    boot=read(usb,command)
    if not boot or read(wifi,command)!=boot:raise RuntimeError('different boot')
    check='set -- $SSH_CONNECTION; ip -4 route get "$1" from "$3" | grep -qw wlan0'
    read(wifi,check)
    read(wifi,check)
    if read(usb,command)!=boot:raise RuntimeError('USB did not reconnect')
    print('PASS Wi-Fi SSH reconnect and USB SSH reconnect on same boot. Cable stayed attached.')


if __name__=='__main__':
    try:verify(run.connect('online'))
    except (OSError,subprocess.SubprocessError,ValueError,RuntimeError):
        raise SystemExit('Wi-Fi recovery path unconfirmed. Keep USB attached.')
