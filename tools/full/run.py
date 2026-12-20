"""Run from repo root. Only dispatch full requests hardware on a fresh boot."""
from pathlib import Path
import hashlib
import subprocess
import sys
import tarfile
import io
import re
import time

cache = Path('build/full')
install = Path('diagnostics/j210-install')
key = Path.home()/'Library/Caches/orchard/private/ssh/id_ed25519'
known = Path('diagnostics/j210-ssh/known_hosts')
pins = {
    'frame':'a0511116a87400e8888842fb45ec65251288fe4a7712d70c099bfd152a4b06e7',
    'frag.spv':'38b7ca5db49fcfd18c7138d94c3e8eccbb425d3e7fcc808f6f276d2d8d82c572',
    'vert.spv':'6c616cd0cb6832037f57c63debbbe42583d4319d0bacbfc70363366157720c4e',
    'libvulkan_asahi.so':'dd76333965ad14f348cdbefc9e91dabea03c05d8c225480e8f604c9c796465c7',
    'libdisplay-info.so.3':'c0c314ecf1e018e0f7feb3647934ffe2d266cd9a99e4978ecb75b452d7326c48',
    'libSPIRV-Tools.so':'3f74c0461e048fdef8396254466bf936fac142cb13e1dcc36de294ec1dc4b6d3',
    'libwayland-client.so.0':'ccae8b4a09ec07ce893cf276697bab766d7e406efe4c42e0149680c755b96437',
}


def bundle():
    out = io.BytesIO()
    with tarfile.open(fileobj=out,mode='w',dereference=True) as tar:
        for name,digest in pins.items():
            path = (cache/'vk/usr/lib' if name.startswith('lib') else cache)/name
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                raise SystemExit('hash mismatch '+name)
            tar.add(path,name)
        for codec in ('h264','hevc'):
            clip = Path('build/perf/clips')/(codec+'-1080p30.mkv')
            tar.add(clip,clip.name)
        for name in ['full/media_status','perf/hwdecode','full/device','perf/bench','perf/scene','perf/present']:
            path = Path('tools/'+name+'.py')
            tar.add(path,path.name)
    return out.getvalue()


def connect():
    for _ in range(60):
        probe = subprocess.run(['sh','tools/full/usb'],capture_output=True,text=True)
        if not probe.returncode:
            ssh = ['ssh','-F','/dev/null','-i',str(key),'-oBatchMode=yes','-oIdentitiesOnly=yes',
                   '-oStrictHostKeyChecking=yes','-oUserKnownHostsFile='+str(known),
                   '-oHostKeyAlias=172.16.42.1','-oConnectTimeout=4','tablet@'+probe.stdout.strip()]
            if not subprocess.run(ssh+['grep -aq apple,j210 /proc/device-tree/compatible'],
                                  capture_output=True,timeout=10).returncode:
                return ssh
        time.sleep(2)
    raise SystemExit('USB SSH unavailable')


def healthy(log):
    return ('GPU firmware 20g81' in log and 'agx 206400000.gpu: firmware up' in log
            and not re.search(r'wedged|stuck in its TA|agx .*?(fault|timeout|timed out|panic)|dart.*fault',log,re.I))


def main(mode):
    archive = bundle()
    password = (install/'password').read_bytes().splitlines()[0]+b'\n'
    if not (password.strip() and key.is_file() and known.is_file()):
        raise SystemExit('missing local SSH prerequisites')
    if mode=='check':
        return 0
    ssh = connect()
    def run(cmd,data=b'',limit=40):
        return subprocess.run(ssh+[cmd],input=data,stdout=subprocess.PIPE,timeout=limit,check=True).stdout.decode()
    def root(cmd):
        return run("sudo -S -p '' "+cmd,password)
    def health():
        log = root('journalctl -k -b -o cat --no-pager')
        print('AGX health', 'OK' if healthy(log) else 'blocked',
              'wedged', 'wedged' in log, 'TA stuck', 'stuck in its TA' in log)
        return healthy(log)
    tmp = run('mktemp -d /dev/shm/j210.XXXXXXXX').strip()
    if not re.fullmatch('/dev/shm/j210[.][a-zA-Z0-9]{8}',tmp):
        raise SystemExit('invalid tmpfs path')
    try:
        cd = 'cd '+tmp+' && '
        run(cd+'tar xf -',archive)
        test = cd+'ulimit -c 0 && DISPLAY=:0 python3 -Bu device.py '
        print(run(test+'inventory'),end='')
        try:
            if run('test -d /sys/class/bluetooth/hci0 && echo yes || echo no').strip()=='yes':
                root('systemctl start bluetooth')
                print('Bluetooth powered', bool(re.search(r'current settings:.*\bpowered\b',root('btmgmt info'))))
                profiles = run('bluetoothctl show')
                print('A2DP source', '0000110a-' in profiles, 'sink', '0000110b-' in profiles)
        except subprocess.SubprocessError:
            print('Bluetooth service or controller check failed')
        for codec in ('h264','hevc'):
            try:
                print(codec,run(cd+'python3 -B hwdecode.py '+codec+'-1080p30.mkv '+codec+' 150',limit=75).strip())
            except subprocess.SubprocessError:
                print(codec,'probe failed')
        run(cd+'LD_LIBRARY_PATH=. python3 -Bc \'import ctypes; ctypes.CDLL("./libvulkan_asahi.so").vk_icdGetInstanceProcAddr\'')
        print('Orchard ICD loaded')
        ready = health()
        for _ in range(45):
            if run('DISPLAY=:0 xset q >/dev/null 2>&1 && echo yes || echo no').strip()=='yes':
                break
            time.sleep(2)
        else:
            raise SystemExit('X11 unavailable')
        hardware = False
        for backend in ['cpu','agx']:
            if backend=='agx' and (mode!='boot' or not ready or not health()):
                print('AGX skipped')
                break
            try:
                print(run(test+backend+" 2>frame.err"),end='')
                hardware = backend=='agx'
            except subprocess.CalledProcessError as err:
                print(err.stdout.decode())
                print(run(cd+"grep -E '^failed line [0-9]+:' frame.err || true").strip())
                print(backend,'failed',err.returncode)
                break
            finally:
                if backend=='agx':
                    hardware = health() and hardware
        print('AGX 窗口绘制', '通过' if hardware else '未通过或跳过')
        print('内置扬声器缺少安全的输出验证，整机验收未通过（退出码 3）')
        return 3
    finally:
        run('rm -rf -- '+tmp)


if __name__=='__main__':
    if sys.argv[1:] not in (['check'],['control'],['boot']):
        raise SystemExit(2)
    class Tee:
        def write(self,data):
            sys.__stdout__.write(data)
            result.write(data)
            result.flush()
        def flush(self):
            sys.__stdout__.flush()
    if sys.argv[1]=='check':
        sys.exit(main('check'))
    with (install/('full-'+('result' if sys.argv[1]=='boot' else 'control')+'.log')).open('w') as result:
        sys.stdout = Tee()
        sys.exit(main(sys.argv[1]))
