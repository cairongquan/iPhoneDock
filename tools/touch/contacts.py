"""Count Linux type B contacts for 10s on the J210 Z2 only. No grab or trace."""
from pathlib import Path
import fcntl
import json
import os
import select
import stat
import struct
import time

EVENT = struct.Struct('@llHHi')
NODE = 'soc/spi@23510c000/touchscreen@0'


def find_touch(sys):
    tree = (sys / 'firmware/devicetree/base').resolve()
    if b'apple,j210' not in (tree/'compatible').read_bytes().split(b'\0'):
        raise ValueError('WRONG_BOARD')
    matches = []
    for spi in (sys/'bus/spi/devices').glob('*'):
        if (spi/'of_node').resolve() != tree/NODE:
            continue
        if (spi/'driver').resolve().name != 'apple-z2' or not (spi/'driver').is_dir():
            raise ValueError('Z2_NOT_BOUND')
        for event in spi.glob('input/input*/event[0-9]*'):
            # Require direct input and MT slot, X, Y, tracking ID capabilities.
            caps = event.parent
            props = int((caps/'properties').read_text().split()[-1], 16)
            bits = int((caps/'capabilities/abs').read_text().split()[-1], 16)
            if props & 2 and all(bits & (1 << code) for code in (47, 53, 54, 57)):
                matches.append(event)
    if len(matches) != 1:
        raise ValueError('NO_UNIQUE_DIRECT_MT_DEVICE')
    return matches[0]


class Counter:
    def __init__(self):
        self.slot = 0
        self.active = set()
        self.starts = self.ends = self.frames = self.peak = 0
        self.changed = False

    def read(self, data):
        if len(data) % EVENT.size:
            raise ValueError('TRUNCATED_EVENT')
        for _, _, kind, code, value in EVENT.iter_unpack(data):
            if kind == 0 and code == 3:
                raise ValueError('SYN_DROPPED_RETRY')
            if kind == 0 and code == 0 and self.changed:
                self.frames += 1
                self.peak = max(self.peak, len(self.active))
                self.changed = False
            if kind != 3:
                continue
            if code == 47:
                self.slot = value
            elif code == 57:
                if value < 0:
                    if self.slot in self.active:
                        self.ends += 1
                    self.active.discard(self.slot)
                else:
                    self.starts += 1
                    self.active.add(self.slot)
                self.changed = True
            elif code in (53, 54):
                self.changed = True

    def report(self):
        return dict(contact_starts=self.starts, contact_ends=self.ends,
                    mt_frames=self.frames, peak=self.peak,
                    active_at_end=len(self.active))


def observe():
    if EVENT.size != 24 or os.uname().machine != 'aarch64':
        raise ValueError('NEED_ARM64_LINUX')
    event = find_touch(Path('/sys'))
    expected = (event/'dev').read_text().strip()
    fd = os.open(Path('/dev/input')/event.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if not stat.S_ISCHR(info.st_mode) or expected != f'{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}':
            raise ValueError('DEVICE_CHANGED')
        counter = Counter()
        # Linux arm64 EVIOCGABS(ABS_MT_SLOT), six 32-bit fields.
        # The first frame need not carry a slot selection.
        state = fcntl.ioctl(fd, 0x8018456f, bytes(24))
        counter.slot = struct.unpack_from('@i', state)[0]
        end = time.monotonic() + 10
        while (remaining := end - time.monotonic()) > 0:
            if not select.select([fd], [], [], remaining)[0]:
                break
            data = os.read(fd, EVENT.size * 64)
            if not data:
                raise ValueError('DISCONNECTED')
            counter.read(data)
        return counter.report()
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        print(json.dumps(observe()))
    except OSError as e:
        raise SystemExit(f'INPUT_UNAVAILABLE errno={e.errno}')
    except ValueError as e:
        raise SystemExit(str(e) if str(e).isupper() else 'INVALID_METADATA')
