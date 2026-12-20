"""Non-root J210 measurements. Inventory by default. Emit only structured JSON."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import threading
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SYS = Path('/sys')
DT = SYS/'firmware/devicetree/base'


def read(p):
    try:
        return p.read_text().strip('\n\0 ')
    except (OSError, UnicodeError):
        return ''


def number(p):
    value = read(p)
    return int(value) if value.isdecimal() else None


def sample():
    clocks = {p.name: number(p/'scaling_cur_freq')
              for p in sorted(SYS.glob('devices/system/cpu/cpufreq/policy*'))}
    temperatures = {p.name: number(p/'temp') for p in SYS.glob('class/thermal/thermal_zone*')}
    return dict(khz=clocks, milli_c=temperatures)


def segment_summary(path):
    try:
        data = path.read_bytes()
    except OSError:
        return dict(state='unavailable')
    if not data or len(data) % 32:
        return dict(state='invalid_length')
    import struct
    records = list(struct.iter_unpack('<QQQII', data))
    return dict(state='present', records=len(records),
                text_candidate=any(iova == 0 and size == 0x44000
                                   for _, iova, _, size, _ in records))


def inventory():
    paths = ['gpu@206400000', 'mbox@206408000']
    nodes = {k: read(DT/'soc'/k/'status') or ('implicit' if (DT/'soc'/k).is_dir() else 'absent')
             for k in paths}
    def drivers(pattern):
        return {p.name: (p/'device/driver').resolve().name if (p/'device/driver').exists() else None
                for p in SYS.glob(pattern)}
    gpu = DT/'soc'/paths[0]
    dri = Path('/usr/lib/aarch64-linux-gnu/dri')
    return dict(gpu_compatible=read(gpu/'compatible').split(chr(0)) if gpu.exists() else [],
                segments=segment_summary(gpu/'apple,segment-ranges'),
                media_nodes=len(list(Path('/dev').glob('media[0-9]*'))),
                modules=[k for k in ('agx','avd','apple_avd2') if (SYS/'module'/k).exists()],
                dri_files=[k for k in ('asahi','swrast','kms_swrast') if (dri/(k+'_dri.so')).exists()],
                tools={k: bool(shutil.which(k)) for k in ('ffmpeg','ffprobe','gst-inspect-1.0')},
                j210='apple,j210' in read(DT/'compatible').split('\0'),
                kernel=platform.release(), arch=platform.machine(), page=os.sysconf('SC_PAGE_SIZE'),
                online=read(SYS/'devices/system/cpu/online'), dt=nodes,
                render=drivers('class/drm/renderD*'), video=drivers('class/video4linux/video*'),
                thermal_types={p.name: read(p/'type') for p in SYS.glob('class/thermal/thermal_zone*')},
                governors={p.name: read(p/'scaling_governor')
                           for p in SYS.glob('devices/system/cpu/cpufreq/policy*')}, sample=sample())


def worker(start, seconds):
    block = bytes(range(256))*4096
    count = 0
    while time.monotonic() < start:
        time.sleep(0.001)
    before = time.monotonic()
    while time.monotonic() < start + seconds:
        hashlib.sha256(block).digest()
        count += 1
    print(json.dumps([before, time.monotonic(), count]))


def cpu(seconds, jobs):
    start = time.monotonic()+1.0
    procs = []
    try:
        for _ in range(jobs):
            procs.append(subprocess.Popen([sys.executable, str(HERE/'bench.py'), '_worker',
                                           str(start), str(seconds)], stdout=subprocess.PIPE))
        results = [json.loads(p.communicate(timeout=seconds+5)[0]) for p in procs]
        if any(p.returncode or t[0]-start > 0.2 or not t[2] for p,t in zip(procs, results)):
            raise RuntimeError('worker timing')
        elapsed = max(t[1] for t in results)-start
        return dict(workers=jobs, sha256_mib_s=round(sum(t[2] for t in results)/elapsed, 2))
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
            p.wait()


def classify(renderer, drivers):
    name = renderer.lower()
    if any(s in name for s in ['llvmpipe', 'softpipe', 'swrast', 'swiftshader', 'software']):
        return 'software'
    # Stock Mesa labels A12 as "Apple M-1 Unknown (G11P …)"; Orchard may say AGX/Apple.
    appleish = ('apple' in name or 'agx' in name or 'g11p' in name)
    if appleish and any('agx' in (d or '') for d in drivers.values()):
        return 'agx_candidate'
    return 'unconfirmed'


def graphics(seconds, size, info, software=False):
    if not software and info.get('j210') and 'agx' not in info['render'].values():
        return dict(path='unconfirmed', error='no_agx_render_node')
    args = [sys.executable, str(HERE/'scene.py')]
    if software:
        args.append('--software')
    args += [str(seconds), *size.split('x')]
    env = os.environ.copy()
    if software:
        env['LIBGL_ALWAYS_SOFTWARE'] = '1'
    result = subprocess.run(args, capture_output=True, timeout=seconds+20, text=True, env=env)
    if result.returncode:
        err = result.stderr.strip().splitlines()
        code = err[-1].split(':')[0] if err else 'process_exit'
        return dict(error=code if code in ['RuntimeError','OSError'] else 'scene_failed',
                    exit=result.returncode)
    data = json.loads(result.stdout)
    data['path'] = classify(data['renderer'], {k:v for k,v in info['render'].items() if k in data['opened_render']})
    if data.get('pixel_test') is not True:
        data['path'] = 'unconfirmed'
        data.setdefault('error', 'pixel_unverified')
        for key in ('fps', 'frames', 'median_ms', 'p95_ms'):
            data.pop(key, None)
    if software and data['path'] != 'software':
        data['error'] = 'software_control_unconfirmed'
    return data


def avd_probe(path, info):
    if not info['video']:
        return dict(error='no_video_device')
    if not any('avd' in (driver or '').lower() for driver in info['video'].values()):
        return dict(error='avd_driver_unconfirmed')
    if not info['media_nodes']:
        return dict(error='no_media_device')
    return decode(path, hardware=True)


def decode(path, hardware=False):
    # Only the generated local Matroska test clips. No playlists, network or audio.
    match = re.fullmatch(r'(h264|hevc|vp9)-1080p(30|60)\.mkv', path.name)
    if not match or not path.is_file():
        raise ValueError('clip')
    codec, hz = match.groups()
    rate = int(hz)
    probe = subprocess.run(['ffprobe','-v','error','-protocol_whitelist','file','-f','matroska',
                            '-select_streams','v:0','-show_entries','stream=codec_name,width,height,r_frame_rate',
                            '-of','json',str(path.resolve())], timeout=10, capture_output=True, check=True)
    stream = json.loads(probe.stdout)['streams'][0]
    expected = dict(codec_name=codec, width=1920, height=1080, r_frame_rate=hz+'/1')
    if any(stream.get(k) != v for k, v in expected.items()):
        raise ValueError('stream')
    result = dict(clip=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if hardware:
        child = subprocess.run([sys.executable, str(HERE/'hwdecode.py'), str(path.resolve()),
                                codec, str(rate*5)], timeout=75, capture_output=True, check=True)
        return dict(result, **json.loads(child.stdout))
    args = ['ffmpeg','-nostdin','-v','error','-xerror','-progress','pipe:1','-nostats',
            '-protocol_whitelist','file','-f','matroska','-hwaccel','none']
    args += ['-c:v', codec]
    args += ['-i',str(path.resolve()),'-map','0:v:0','-an','-fps_mode','passthrough','-f','null','-']
    start = time.monotonic()
    r = subprocess.run(args, capture_output=True, timeout=75, text=True)
    elapsed = time.monotonic()-start
    frames = re.findall(r'^frame=\s*(\d+)$', r.stdout, re.M)
    result['decoder'] = 'cpu'
    if r.returncode or not frames or int(frames[-1]) != rate*5 or 'progress=end' not in r.stdout:
        return dict(result, error='unsupported_or_incomplete', exit=r.returncode)
    return dict(result, frames=int(frames[-1]), decode_fps=round(int(frames[-1])/elapsed, 2),
                realtime_ratio=round(5/elapsed, 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cpu', action='store_true')
    ap.add_argument('--gpu', action='store_true')
    ap.add_argument('--seconds', type=int, choices=range(1,31), default=5, metavar='1..30')
    ap.add_argument('--size', choices=['640x360','1280x720','1920x1080','2048x1536'], default='1280x720')
    ap.add_argument('--clips', type=Path)
    ap.add_argument('--stateless', action='store_true', help='also try explicit V4L2 Request decoding')
    ap.add_argument('--lab', action='store_true', help='clearly label non-device rehearsal')
    args = ap.parse_args()
    if args.stateless and not args.clips:
        ap.error('--stateless needs --clips')
    info = inventory()
    if not info['j210'] and not args.lab:
        ap.error('not J210, use --lab for a rehearsal')
    report = dict(environment='lab' if args.lab else 'j210', inventory=info, tests={})

    def measure(name, fn):
        before = sample()
        start = time.monotonic()
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        ticks = []
        stop = threading.Event()

        def monitor():
            while not stop.wait(0.5):
                ticks.append(sample())

        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()
        try:
            value = fn()
        except (OSError, ValueError, KeyError, IndexError, RuntimeError, subprocess.SubprocessError) as exc:
            reason = str(exc) if isinstance(exc, ValueError) else ''
            value = dict(error={'clip':'invalid_or_missing_clip', 'stream':'stream_mismatch'}.get(
                reason, type(exc).__name__))
        finally:
            stop.set()
            thread.join()
        end = resource.getrusage(resource.RUSAGE_CHILDREN)
        used = end.ru_utime + end.ru_stime - usage.ru_utime - usage.ru_stime
        report['tests'][name] = dict(value, before=before, every_500ms=ticks, after=sample(),
            child_cpu_pct=round(100*used/(time.monotonic()-start), 1))

    if args.cpu:
        jobs = min(6, len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else os.cpu_count() or 1)
        measure('single', lambda: cpu(args.seconds, 1))
        if jobs > 1:
            measure('multi', lambda: cpu(args.seconds, jobs))
    if args.gpu:
        measure('egl_software', lambda: graphics(args.seconds, args.size, info, software=True))
        measure('egl', lambda: graphics(args.seconds, args.size, info))
    if args.clips:
        for codec in ['h264','hevc','vp9']:
            for rate in [30,60]:
                clip = args.clips/f'{codec}-1080p{rate}.mkv'
                measure(clip.stem, lambda: decode(clip))
                if args.stateless:
                    measure(clip.stem+'-avd', lambda: avd_probe(clip, info))
    print(json.dumps(report, indent=2))
    return int(any('error' in r for r in report['tests'].values()))


if __name__ == '__main__':
    if sys.argv[1:2] == ['_worker']:
        worker(float(sys.argv[2]), int(sys.argv[3]))
    else:
        sys.exit(main())
