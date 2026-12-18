"""Explicit GStreamer V4L2 Request decoder probe, run in a separate process."""
import json
import os
from pathlib import Path
import re
import sys
import time


def opened_avd():
    for fd in Path('/proc/self/fd').glob('*'):
        try:
            target = os.readlink(fd)
        except OSError:
            continue
        if re.fullmatch('/dev/video[0-9]+', target):
            driver = Path('/sys/class/video4linux')/Path(target).name/'device/driver'
            if driver.exists() and 'avd' in driver.resolve().name.lower():
                return Path(target).name
    return None


def verdict(eos, count, expected, device):
    if not eos or count != expected:
        return dict(error='incomplete_decode')
    if not device:
        return dict(error='avd_fd_unconfirmed')
    return dict(path='avd_candidate', device=device)


def run(filename, codec, expected):
    fmt = {'h264':'h264', 'hevc':'h265', 'vp9':'vp9'}[codec]
    decoder = 'v4l2sl'+fmt+'dec'
    if not list(Path('/dev').glob('video[0-9]*')):
        return dict(error='no_video_device', decoder=decoder)
    try:
        import gi
        gi.require_version('Gst', '1.0')
        from gi.repository import Gst
    except (ImportError, ValueError):
        return dict(error='missing_gst_bindings', decoder=decoder)
    Gst.init(None)
    chain = ['filesrc', 'matroskademux', fmt+'parse', decoder, 'fakesink']
    for name in chain:
        if not Gst.ElementFactory.find(name):
            return dict(error='missing_element', element=name, decoder=decoder)
    pipeline = Gst.parse_launch('filesrc name=src ! matroskademux ! '+fmt+'parse ! '+
                                decoder+' ! fakesink name=out sync=false signal-handoffs=true')
    pipeline.get_by_name('src').set_property('location', filename)
    count, device = 0, None

    def received(sink, buffer, pad):
        nonlocal count, device
        count += 1
        if count <= 3 and not device:
            device = opened_avd()

    pipeline.get_by_name('out').connect('handoff', received)
    start = time.monotonic()
    try:
        pipeline.set_state(Gst.State.PLAYING)
        msg = pipeline.get_bus().timed_pop_filtered(60*Gst.SECOND, Gst.MessageType.EOS | Gst.MessageType.ERROR)
        elapsed = time.monotonic()-start
        result = verdict(msg is not None and msg.type == Gst.MessageType.EOS, count, expected, device)
        return dict(result, decoder=decoder, frames=count, decode_fps=round(count/elapsed, 2))
    finally:
        pipeline.set_state(Gst.State.NULL)


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1], sys.argv[2], int(sys.argv[3]))))
