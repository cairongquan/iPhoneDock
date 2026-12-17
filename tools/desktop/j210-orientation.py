#!/usr/bin/env python3
"""Follow an Apple AOP accelerometer in the standard device frame, if present."""
from pathlib import Path
import math
import subprocess
import sys
import time

def direction(x,y,z):
    # +X toward the right edge, +Y toward the top edge, +Z out of the panel.
    norm = math.hypot(x,y,z)
    if not math.isfinite(norm) or norm == 0 or max(abs(x),abs(y)) < norm * .82:
        return None
    if abs(x) > abs(y):
        return 'right' if x > 0 else 'left'
    return 'normal' if y > 0 else 'inverted'

class Stable:
    def __init__(self):
        self.applied = self.candidate = None
        self.count = 0

    def feed(self, xyz):
        now = direction(*xyz)
        self.count = self.count + 1 if self.candidate == now else 1
        self.candidate = now
        if now and now != self.applied and self.count >= 4:
            self.applied = now
            return now
        return None

def find(root):
    for d in root.glob('iio:device*'):
        try:
            if (d/'name').read_text().strip() == 'apple-aop-accel':
                paths = [d/('in_accel_'+axis+'_raw') for axis in 'xyz']
                if all(p.is_file() for p in paths):
                    return paths
        except OSError:
            continue
    return None

def main():
    paths = find(Path('/sys/bus/iio/devices'))
    if not paths:
        print('No Apple AOP accelerometer. Manual rotation retained.')
        return
    if sys.argv[1:] == ['--check']:
        print('Accelerometer nodes present. Axis calibration unverified.')
        return
    if sys.argv[1:]:
        raise SystemExit('usage: j210-orientation [--check]')
    state = Stable()
    switch = Path.home()/'.local/bin/j210-screen'
    failures = 0
    while True:
        try:
            xyz = [float(p.read_text()) for p in paths]
            failures = 0
        except (OSError, ValueError):
            failures += 1
            state.count = 0
            if failures >= 5:
                raise SystemExit('No stable sensor readings. Manual rotation retained.')
        else:
            target = state.feed(xyz)
            if target:
                subprocess.run([switch,target],check=True,timeout=8)
        time.sleep(.25)

if __name__ == '__main__':
    main()
