import tempfile
from pathlib import Path
from contacts import Counter, EVENT, NODE, find_touch


def reject(fn, reason):
    try:
        fn()
    except ValueError as e:
        assert str(e) == reason
    else:
        raise AssertionError(reason)


with tempfile.TemporaryDirectory() as tmp:
    sys = Path(tmp)
    tree = sys/'firmware/devicetree/base'
    (tree/NODE).mkdir(parents=True)
    (tree/'compatible').write_bytes(b'apple,other\0')
    reject(lambda: find_touch(sys), 'WRONG_BOARD')
    (tree/'compatible').write_bytes(b'apple,j210\0')
    dev = sys/'bus/spi/devices/spi0.0'
    dev.mkdir(parents=True)
    (dev/'of_node').symlink_to(tree/NODE)
    reject(lambda: find_touch(sys), 'Z2_NOT_BOUND')
    (dev/'apple-z2').mkdir()
    (dev/'driver').symlink_to(dev/'apple-z2')
    for i in range(2):
        cap = dev/f'input/input{i}'
        (cap/'capabilities').mkdir(parents=True)
        (cap/'properties').write_text('2')
        bits = sum(1 << n for n in (47,53,54,57)) if i else 3
        (cap/'capabilities/abs').write_text(hex(bits))
        (cap/f'event{i}').mkdir()
    assert find_touch(sys).name == 'event1'
    (cap/'event2').mkdir()
    reject(lambda: find_touch(sys), 'NO_UNIQUE_DIRECT_MT_DEVICE')

counter = Counter()
assert counter.report()['mt_frames'] == 0
for t, c, v in [(1,30,1),(0,0,0),(3,57,88),(3,53,901),(3,47,1),(3,57,90),
                (0,0,0),(3,57,-1),(3,47,0),(3,57,-1),(0,0,0)]:
    counter.read(EVENT.pack(0,0,t,c,v))
assert counter.report() == dict(contact_starts=2, contact_ends=2, mt_frames=2, peak=2, active_at_end=0)
reject(lambda: counter.read(EVENT.pack(0,0,0,3,0)), 'SYN_DROPPED_RETRY')
reject(lambda: counter.read(b'x'), 'TRUNCATED_EVENT')
print('DUAL_MT_OK board, binding, touch-only capabilities, two slots, dropped events')
