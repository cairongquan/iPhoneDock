"""Check decoder prerequisites independently of actual hardware decoding."""
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst
Gst.init(None)
print('V4L2 codecs plugin', bool(Gst.Registry.get().find_plugin('v4l2codecs')))
for codec, fmt in [('h264','h264'),('hevc','h265'),('vp9','vp9')]:
    print(codec,'decoder factory',bool(Gst.ElementFactory.find('v4l2sl'+fmt+'dec')))
    for rate in (30,60):
        name = f'{codec}-1080p{rate}.mkv'
        pipeline = Gst.parse_launch(f'filesrc location={name} ! matroskademux ! {fmt}parse ! '
                                    'fakesink name=out sync=false signal-handoffs=true')
        frames = []
        pipeline.get_by_name('out').connect('handoff',lambda *args: frames.append(1))
        try:
            pipeline.set_state(Gst.State.PLAYING)
            msg = pipeline.get_bus().timed_pop_filtered(15*Gst.SECOND, Gst.MessageType.EOS | Gst.MessageType.ERROR)
            if not msg or msg.type != Gst.MessageType.EOS or len(frames) != rate*5:
                raise RuntimeError((name, len(frames)))
            print(name, 'parsed buffers', len(frames))
        finally:
            pipeline.set_state(Gst.State.NULL)
