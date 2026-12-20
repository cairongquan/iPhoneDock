import json
from pathlib import Path
import struct
from unittest import TestCase, main
from unittest.mock import Mock, patch

import bench
import hwdecode
import present
import linear
import scene


class Controls(TestCase):
    def test_sync_timeout_with_zero_gl_error(self):
        result = dict(gl_error=0, renderer='Apple G11P B1', opened_render=['renderD128'],
                      sync_ms=5163.216)
        for ms in (5163.216, 5000):
            self.assertEqual(scene.sync_error(dict(result, sync_ms=ms), False), 'possible_agx_timeout')
        self.assertIsNone(scene.sync_error(dict(result, sync_ms=1.096), False))
        self.assertEqual(scene.sync_error(dict(result, opened_render=[]), False), 'unconfirmed_renderer')
        self.assertEqual(scene.sync_error(dict(result, gl_error=1282), False), 'gl_error')
        self.assertIsNone(scene.sync_error(result, True))

    def test_dmabuf_stride_and_sync(self):
        t = linear.Target.__new__(linear.Target)
        t.w, t.h, t.stride, t.fd = 1, 2, 8, 12
        t.mapping = b'abcd----efgh----'
        with patch('linear.fcntl.ioctl') as sync:
            self.assertEqual(t.pixels(), b'abcdefgh')
            self.assertEqual([struct.unpack('Q', call.args[2])[0] for call in sync.call_args_list],
                             [1, 5])
            t.mapping = None
            with self.assertRaises(TypeError):
                t.pixels()
            self.assertEqual(sync.call_args.args[2], struct.pack('Q',5))

    def test_x11_readback(self):
        image = Mock()
        image.get_width.return_value = 1
        image.get_height.return_value = 2
        image.get_rowstride.return_value = 4
        image.get_n_channels.return_value = 3
        image.get_pixels.return_value = bytes([1,2,3,0,4,5,6,0])
        rgba = bytes([1,2,3,255,4,5,6,255])
        self.assertTrue(present.matches(image,rgba,1,2))
        self.assertFalse(present.matches(image,rgba,2,1))
        self.assertFalse(present.matches(image,rgba[4:]+rgba[:4],1,2))
        self.assertFalse(present.matches(None,rgba,1,2))

    def test_renderer(self):
        agx = {'renderD128':'agx'}
        self.assertEqual(bench.classify('llvmpipe (Apple)', agx), 'software')
        self.assertEqual(bench.classify('Apple A12', {}), 'unconfirmed')
        self.assertEqual(bench.classify('Apple A12', agx), 'agx_candidate')

    def test_unrelated_render_node(self):
        data = dict(renderer='Apple A12', opened_render=['renderD129'], pixel_test=True)
        with patch('bench.subprocess.run', return_value=Mock(returncode=0,stdout=json.dumps(data))):
            gl = bench.graphics(1,'640x360',dict(render={'renderD128':'agx'}))
            self.assertEqual(gl['path'], 'unconfirmed')

    def test_bad_pixels_reject_timing(self):
        for result in (False, None):
            data = dict(renderer='G11P', opened_render=['renderD128'], pixel_test=result,
                        fps=999, median_ms=0.1, p95_ms=1, frames=100)
            with patch('bench.subprocess.run', return_value=Mock(returncode=0, stdout=json.dumps(data))):
                gl = bench.graphics(1,'640x360',dict(render={'renderD128':'agx'}))
            self.assertEqual(gl['path'], 'unconfirmed')
            self.assertIn('error', gl)
            self.assertFalse({'fps','median_ms','p95_ms','frames'} & gl.keys())

    def test_no_agx(self):
        with patch('bench.subprocess.run') as run:
            result = bench.graphics(1,'640x360',dict(j210=True,render={}))
            self.assertEqual(result['error'], 'no_agx_render_node')
            run.assert_not_called()

    def test_avd_preflight(self):
        with patch('bench.decode') as decode:
            for video, media, error in [({},0,'no_video_device'),
                    ({'video0':'uvcvideo'},1,'avd_driver_unconfirmed'),
                    ({'video0':'apple-avd2'},0,'no_media_device')]:
                result = bench.avd_probe(None,dict(video=video,media_nodes=media))
                self.assertEqual(result['error'], error)
            decode.assert_not_called()
            bench.avd_probe(None,dict(video={'video1':'apple-avd2'},media_nodes=1))
            decode.assert_called_once_with(None,hardware=True)

    def test_segment_layout(self):
        def check(*args):
            f = Mock()
            f.read_bytes.return_value = struct.pack('<QQQII', *args)
            return bench.segment_summary(f)['text_candidate']
        self.assertTrue(check(1,0,0,0x44000,0))
        self.assertFalse(check(1,0,0x44000,0,0))
        self.assertFalse(check(1,1,0,0x44000,0))

    def test_missing_node(self):
        with patch.object(Path,'glob',return_value=[]):
            self.assertEqual(hwdecode.run('unused','hevc',150)['error'],'no_video_device')

    def test_avd(self):
        for eos,n,dev in [(False,150,'video0'),(True,149,'video0'),(True,150,None)]:
            self.assertIn('error',hwdecode.verdict(eos,n,150,dev))
        self.assertEqual(hwdecode.verdict(True,150,150,'video0')['path'],'avd_candidate')

    def test_clip(self):
        with self.assertRaises(ValueError):
            bench.decode(Path('unexpected.m3u8'))

    def test_short_cpu_decode(self):
        stream = dict(codec_name='h264',width=1920,height=1080,r_frame_rate='30/1')
        responses = [Mock(stdout=json.dumps(dict(streams=[stream]))),
                     Mock(stdout='frame=149\nprogress=end\n',returncode=0)]
        with patch.object(Path,'is_file',return_value=True), patch.object(Path,'read_bytes',return_value=b''), \
                patch('bench.subprocess.run', side_effect=responses):
            self.assertIn('error',bench.decode(Path('h264-1080p30.mkv')))


if __name__ == '__main__':
    main()
