"""Inspect the local candidate and confirm refusal in a non-J210 VM."""
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT/'build/v031'
CANDIDATE = BUILD/'exchange/candidate.cpio.gz'
def read(name):
    return subprocess.check_output(['tar','-xOf',str(CANDIDATE),name],env=dict(os.environ,LC_ALL='C'))
def require(ok, why):
    if not ok:
        raise ValueError(why)
def main():
    names=set(subprocess.check_output(['tar','tf',str(CANDIDATE)],env=dict(os.environ,LC_ALL='C')).decode().splitlines())
    expected={'.','bin','bin/busybox','bin/sh','sbin','sbin/authorize-key','sbin/recovery-start-ssh','usr','usr/bin','usr/bin/dropbearkey','usr/sbin','usr/sbin/dropbear','usr/lib','usr/lib/libz.so.1','usr/lib/libutmps.so.0.1','usr/lib/libskarnet.so.2.14','lib','lib/ld-musl-aarch64.so.1','lib/libc.musl-aarch64.so.1','dev','etc','etc/passwd','etc/group','etc/shadow','etc/shells','proc','sys','root','run','tmp','init'}
    require(names==expected,'Unexpected archive contents')
    require(read('init')==(ROOT/'tools/j210-recovery/init').read_bytes(),'Init differs')
    for source,dest in [('authorize-key','sbin/authorize-key'),('start-ssh','sbin/recovery-start-ssh')]:
        require(read(dest)==(ROOT/'upstream/j210/o/boot/initramfs/recovery'/source).read_bytes(),'SSH input differs')
    for name in names:
        if name != "lib/libc.musl-aarch64.so.1" and (name.endswith(('.so.1','.so.0.1','.so.2.14')) or name in ('bin/busybox','usr/bin/dropbearkey','usr/sbin/dropbear')):
            data=read(name)
            require(data[:6]==b'\x7fELF\x02\x01' and data[18:20]==b'\xb7\0',name+' not arm64')
    source=read('init')
    require(b'modprobe' not in source and b'/dev/nvme' not in source,'Unexpected storage path')
    require(b'iphonedock.diagnostic=1' in source and b'apple,j210' in source,'Missing gate')
    result=subprocess.run(['./launcher','candidate-test'],cwd=BUILD,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=45)
    (BUILD/'candidate-reject.log').write_bytes(result.stdout)
    result.check_returncode()
    require(b'J210_BOARD_REJECTED' in result.stdout.splitlines(),'Missing board rejection')
    require(b'J210_USB_READY' not in result.stdout,'Unexpected USB branch')
    print('Candidate archive, arm64 executables, SSH inputs and non-J210 rejection verified')
    print('bytes',CANDIDATE.stat().st_size,'sha256',hashlib.sha256(CANDIDATE.read_bytes()).hexdigest())
    print('Hardware readiness: BLOCKED, see docs/results/T04-J210.md')
if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
