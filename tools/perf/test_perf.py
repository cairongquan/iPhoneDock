import json
from pathlib import Path
import struct
from unittest import TestCase, main
from unittest.mock import Mock, patch

import bench
import hwdecode


class Controls(TestCase):
    def test_renderer(self):
        agx = {'renderD128':'agx'}
        self.assertEqual(bench.classify('llvmpipe (Apple)', agx), 'software')
        self.assertEqual(bench.classify('Apple A12', {}), 'unconfirmed')
        self.assertEqual(bench.classify('Apple A12', agx), 'agx_candidate')

    def test_unrelated_render_node(self):
        data = dict(renderer='Apple A12', opened_render=['renderD129'])
        with patch('bench.subprocess.run', return_value=Mock(returncode=0,stdout=json.dumps(data))):
            gl = bench.graphics(1,'640x360',dict(render={'renderD128':'agx'}))
            self.assertEqual(gl['path'], 'unconfirmed')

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
