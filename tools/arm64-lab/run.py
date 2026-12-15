"""Run from build/v031 on a Mac with Virtualization.framework."""
import os
import pathlib
import subprocess
import selectors
import sys
import time

def guest(mode):
    online = mode == 'prepare'
    log = pathlib.Path(mode + '.log')
    with subprocess.Popen(['./launcher', 'prepare' if online else 'build'],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, bufsize=0) as proc, log.open('wb') as out:
        with selectors.DefaultSelector() as sel:
            sel.register(proc.stdout, selectors.EVENT_READ)
            deadline = time.monotonic() + (10800 if mode == 'kernel' else 900)
            stage = 0
            buf = b''
            try:
                while time.monotonic() < deadline:
                    if not sel.select(3):
                        if proc.poll() is not None:
                            break
                        continue
                    data = os.read(proc.stdout.fileno(), 4096)
                    if not data:
                        break
                    out.write(data)
                    out.flush()
                    buf = (buf + data)[-8192:]
                    if stage == 0 and b'login:' in buf:
                        proc.stdin.write(b'root\n')
                        stage, buf = 1, b''
                    elif stage == 1 and b':~#' in buf:
                        script = 'guest.sh' if mode == 'desktop' else 'lab/guest.sh'
                        cmd = ('mount -t virtiofs exchange /mnt && sh /mnt/' + script + ' ' +
                               mode + '; echo GUEST_EXIT=$?; poweroff -f\n')
                        proc.stdin.write(cmd.encode())
                        stage, buf = 2, b''
            finally:
                if proc.poll() is None:
                    try:
                        proc.wait(timeout=8)
                    except subprocess.TimeoutExpired:
                        proc.terminate()
        if proc.wait() or b'\nGUEST_EXIT=0\r' not in buf:
            raise SystemExit('Guest failed, see ' + str(log))

def smoke():
    result = subprocess.run(['./launcher', 'lab'], stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    pathlib.Path('loopback.log').write_bytes(result.stdout)
    result.check_returncode()
    for marker in (b'LAB_UNAUTHORIZED_KEY_REJECTED', b'LAB_LOGIN_1 Linux aarch64', b'LAB_SERVER_RESTARTED', b'LAB_LOGIN_2 Linux aarch64', b'LAB_LOOPBACK_OK'):
        if marker not in result.stdout.splitlines():
            raise SystemExit('Missing marker, see loopback.log')
        print(marker.decode())

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('prepare', 'check', 'kernel', 'lab', 'candidate', 'desktop'):
        raise SystemExit('Expected prepare, check, kernel, candidate, desktop or lab')
    if sys.argv[1] != 'lab':
        guest(sys.argv[1])
    if sys.argv[1] != 'desktop':
        smoke()
