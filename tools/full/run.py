"""Run from repo root. Online and fresh boot share the same hardware gates."""
from pathlib import Path
import hashlib
import json
import os
import report
import fcntl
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
    'frame':'fb98221d06eb098b17bd9c9a12a145d92c652215ae2f20d95cdabbd8e14cc100',
    'frag.spv':'38b7ca5db49fcfd18c7138d94c3e8eccbb425d3e7fcc808f6f276d2d8d82c572',
    'vert.spv':'6c616cd0cb6832037f57c63debbbe42583d4319d0bacbfc70363366157720c4e',
    'libvulkan_asahi.so':'dd76333965ad14f348cdbefc9e91dabea03c05d8c225480e8f604c9c796465c7',
    'libdisplay-info.so.3':'c0c314ecf1e018e0f7feb3647934ffe2d266cd9a99e4978ecb75b452d7326c48',
    'libSPIRV-Tools.so':'3f74c0461e048fdef8396254466bf936fac142cb13e1dcc36de294ec1dc4b6d3',
    'libwayland-client.so.0':'ccae8b4a09ec07ce893cf276697bab766d7e406efe4c42e0149680c755b96437',
}


xvfb_pin='2d1cfb5cd9ab9c453a3cdb8193e737deb1d89165213c5b94671f26bb7afa839b'


def bundle():
    out = io.BytesIO()
    with tarfile.open(fileobj=out,mode='w',dereference=True) as tar:
        for name,digest in pins.items():
            path = (cache/'vk/usr/lib' if name.startswith('lib') else cache)/name
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                raise SystemExit('hash mismatch '+name)
            tar.add(path,name)
        for name,digest in [('xephyr.deb','dfe13103dac2985202ee5650bd634db6ec9d2d6e3276d999b6cd4c8dc8c0e02a'),
                            ('xv.deb','d9e35a0c8ec2065654f5f9d71021808fe310213729b766ea19870574618f8aa7')]:
            if (cache/name).exists():
                if hashlib.sha256((cache/name).read_bytes()).hexdigest()!=digest:
                    raise ValueError(name+' hash mismatch')
                tar.add(cache/name,name)
        xvfb=cache/'xvfb.deb'
        if xvfb.exists():
            if hashlib.sha256(xvfb.read_bytes()).hexdigest()!=xvfb_pin:
                raise ValueError('Xvfb hash mismatch')
            tar.add(xvfb,'xvfb.deb')
        for codec in ('h264','hevc'):
            clip = Path('build/perf/clips')/(codec+'-1080p30.mkv')
            tar.add(clip,clip.name)
        tar.add('tools/full/webgl.html','webgl.html')
        for name in ['full/pixmap_probe','full/compositor_probe','full/xfce_probe','full/gles_compare','full/browser_probe','full/workspace','full/media_status','perf/hwdecode','full/device','perf/bench','perf/scene','perf/present']:
            path = Path('tools/'+name+'.py')
            tar.add(path,path.name)
    return out.getvalue()


def connect(mode='boot'):
    online=mode in ('online','workspace')
    limit=20 if online else 120
    print(f'正在检查 Debian USB 网卡和 J210 SSH，连接时限 {limit} 秒…',flush=True)
    start=time.monotonic()
    deadline=start+limit
    notice=start
    reason='未找到唯一的 Debian USB 网卡'
    while time.monotonic()<deadline:
        try:
            reason='等待 USB 网卡和邻居地址'
            probe=subprocess.run(['sh','tools/full/usb'],capture_output=True,text=True,
                                 timeout=min(5,max(.01,deadline-time.monotonic())))
            if probe.returncode:
                if online and '未找到唯一的 Debian USB 网卡' in probe.stderr:
                    usb=subprocess.run(['ioreg','-p','IOUSB','-w0'],capture_output=True,text=True,
                                       timeout=min(2,max(.01,deadline-time.monotonic())))
                    if 'DFU Mode' in usb.stdout:
                        raise SystemExit('检测到 DFU 模式，未找到 Debian USB 网卡。online 只能测试已启动的系统。'
                                         '若目标 iPad 在 DFU 且辅助板已就绪，引导并测试请用 ./iphonedock_test.sh full（有黑屏风险）。')
            else:
                reason='已找到 USB 网卡，等待 SSH 和 J210 机型验证'
                ssh = ['ssh','-F','/dev/null','-i',str(key),'-oBatchMode=yes','-oIdentitiesOnly=yes',
                       '-oStrictHostKeyChecking=yes','-oUserKnownHostsFile='+str(known),
                       '-oHostKeyAlias=172.16.42.1','-oConnectTimeout=4','tablet@'+probe.stdout.strip()]
                if not subprocess.run(ssh+['grep -aq apple,j210 /proc/device-tree/compatible'],
                                      capture_output=True,timeout=min(6,max(.01,deadline-time.monotonic()))).returncode:
                    print('J210 USB SSH 已连接，机型验证通过。',flush=True)
                    return ssh
        except subprocess.TimeoutExpired:
            pass
        now=time.monotonic()
        if notice<=now<deadline:
            print(f'{reason}（已等待 {int(now-start)} 秒，可按 Ctrl+C 取消）',flush=True)
            notice=now+5
        time.sleep(max(0,min(2,deadline-now)))
    raise SystemExit(f'连接超时，{reason}。请检查 USB 数据线和 Debian 启动状态，未开始测试。')


def healthy(log):
    return ('GPU firmware 20g81' in log and 'agx 206400000.gpu: firmware up' in log
            and not re.search(r'wedged|stuck in its TA|agx .*?(fault|timeout|timed out|panic)|dart.*fault',log,re.I))


def main(mode, result_path=None, ssh=None):
    archive = bundle() if mode!='workspace' else None
    password = (install/'password').read_bytes().splitlines()[0]+b'\n'
    if not (password.strip() and key.is_file() and known.is_file()):
        raise SystemExit('missing local SSH prerequisites')
    if mode=='check':
        return 0
    results={'mode':mode,'started':int(time.time())}
    ssh = ssh or connect(mode)
    def run(cmd,data=b'',limit=40):
        return subprocess.run(ssh+[cmd],input=data,stdout=subprocess.PIPE,timeout=limit,check=True).stdout.decode()
    def root(cmd):
        return run("sudo -S -p '' "+cmd,password)
    def health():
        log = root('journalctl -k -b -o cat --no-pager')
        print('AGX health', 'OK' if healthy(log) else 'blocked',
              'wedged', 'wedged' in log, 'TA stuck', 'stuck in its TA' in log)
        return healthy(log)
    def foreground():
        props=run('s=$(loginctl show-seat seat0 -p ActiveSession --value) && test -n "$s" && '
                  'loginctl show-session "$s" -p Type -p Class -p Display -p Active -p LockedHint || true')
        return report.active(props)
    if mode=='workspace':
        if not foreground():
            raise SystemExit('当前桌面未在前台，未打开 GPU 工作区。')
        if not health():
            raise SystemExit('AGX 状态异常，停止。')
        print('工作区运行期间请保持 USB 连接，关闭 Weston 窗口即可退出。')
        proc=subprocess.run(ssh+['export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u); '
                                 'ulimit -c 0; exec python3 -Bu -'],
                            input=Path('tools/full/workspace.py').read_bytes())
        return proc.returncode if health() else 3
    tmp = run('mktemp -d /dev/shm/j210.XXXXXXXX').strip()
    if not re.fullmatch('/dev/shm/j210[.][a-zA-Z0-9]{8}',tmp):
        raise SystemExit('invalid tmpfs path')
    try:
        cd = 'cd '+tmp+' && '
        run(cd+'tar xf -',archive)
        test = cd+'ulimit -c 0 && DISPLAY=:0 python3 -Bu device.py '
        inventory=run(test+'inventory')
        print(inventory,end='')
        results['cpu']='CPU peak PASS' in inventory
        for line in inventory.splitlines():
            if line.startswith('J210 media '):
                results['media']=json.loads(line[len('J210 media '):])
        try:
            if run('test -d /sys/class/bluetooth/hci0 && echo yes || echo no').strip()=='yes':
                root('systemctl start bluetooth')
                powered=bool(re.search(r'current settings:.*\bpowered\b',root('btmgmt info')))
                print('Bluetooth powered',powered)
                profiles = run('bluetoothctl show')
                results['bluetooth']=powered and all(p in profiles for p in ('0000110a-','0000110b-'))
                print('A2DP source', '0000110a-' in profiles, 'sink', '0000110b-' in profiles)
        except subprocess.SubprocessError:
            print('Bluetooth service or controller check failed')
        for codec in ('h264','hevc'):
            try:
                results[codec]=json.loads(run(cd+'python3 -B hwdecode.py '+codec+'-1080p30.mkv '+codec+' 150',limit=75))
                print(codec,results[codec])
            except subprocess.SubprocessError:
                print(codec,'probe failed')
        run(cd+'LD_LIBRARY_PATH=. python3 -Bc \'import ctypes; ctypes.CDLL("./libvulkan_asahi.so").vk_icdGetInstanceProcAddr\'')
        print('Orchard ICD loaded')
        ready = health()
        for _ in range(45 if mode=='boot' else 1):
            if foreground() and run('DISPLAY=:0 xset q >/dev/null 2>&1 && echo yes || echo no').strip()=='yes':
                results['foreground']=True
                break
            if mode=='boot':
                time.sleep(2)
        virtual=run(cd+'if test -f xvfb.deb; then dpkg-deb -x xvfb.deb . && echo yes; fi').strip()=='yes'
        xvfb=('ulimit -c 0 && export TMPDIR=$PWD PATH=$PWD/usr/bin:$PATH XDG_RUNTIME_DIR=/run/user/$(id -u) '
              'J210_VIRTUAL=1 && ./usr/bin/xvfb-run -a -s "-screen 0 1536x2048x24 -nolisten tcp" python3 -Bu ')
        if results.get('foreground'):
            results['surface']='内屏 X11'
            try:
                output=run('python3 -B -',Path('tools/full/launcher_probe.py').read_bytes(),limit=5)
                results['saved_launchers']=json.loads(output)
            except (subprocess.SubprocessError,ValueError):
                results['saved_launchers']={'error':'probe-failed'}
            print('XFCE 已保存的启动器关联',results['saved_launchers'])
            if ready:
                try:
                    results['login_gl']=run('python3 -B -',Path('tools/full/login_probe.py').read_bytes(),limit=28).strip()
                except subprocess.SubprocessError:
                    results['login_gl']='probe-failed'
                print('XFCE panel GL',results['login_gl'])
                if not foreground():
                    results['foreground']=False
                    print('面板探测期间前台会话改变，停止内屏测试。')
                    return report.save(result_path,results)
                ready=health()
                if ready and results['login_gl']=='A12':
                    try:
                        output=run(cd+'ulimit -c 0 && DISPLAY=:0 python3 -B compositor_probe.py',limit=9)
                        results['login_overlay']=json.loads(output)
                    except (subprocess.SubprocessError,ValueError):
                        results['login_overlay']={'error':'probe-failed'}
                    print('XFCE 合成输出对照（不判定 GPU 后端）',results['login_overlay'])
        elif virtual:
            print('桌面不在前台，使用私有 Xvfb，跳过内屏验收')
            results['surface']='Xvfb 离屏'
            test=cd+xvfb+'device.py '
        else:
            results['surface']='无活动桌面或临时 Xvfb'
            return report.save(result_path,results)
        hardware=False
        for backend in ['cpu','agx']:
            if backend=='agx' and (mode=='control' or not ready or not health()):
                print('AGX skipped')
                break
            if results.get('foreground') and not foreground():
                results['foreground']=False
                break
            try:
                output=run(test+backend+" 2>frame.err")
                print(output,end='')
                hardware=backend=='agx' and '24 distinct RGBA frames verified' in output and 'x11_rgb_pixels' in output
                if hardware:
                    results['joint']='CPU + AGX overlap True' in output
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as err:
                print((err.stdout or b'').decode(errors='replace'))
                print(run(cd+"grep -E '^failed line [0-9]+:' frame.err || true").strip())
                print(backend,'failed')
                break
            finally:
                if backend=='agx':
                    hardware=health() and hardware
        results['agx']=hardware
        if results.get('foreground'):
            results['foreground']=foreground()
        if hardware and results.get('foreground') and health():
            try:
                cmd=cd+'python3 -B -c "import device,sys; sys.exit(not device.cool())" && '+(
                    'ulimit -c 0 && DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) python3 -Bu workspace.py --panel')
                panel=json.loads(run(cmd,limit=32))
                if not foreground():
                    panel['error']='测试期间退出前台'
                if not health():
                    panel['error']='AGX fault'
                results['panel_workspace']=panel
                print('X11 workspace',panel)
            except (subprocess.SubprocessError,ValueError):
                results['panel_workspace']={'error':'内屏合成测试失败'}
        if hardware and results.get('foreground') and foreground() and health():
            try:
                xfce=json.loads(run(cd+'ulimit -c 0 && DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u) '
                    'timeout -k 4 60 python3 -Bu xfce_probe.py',limit=70))
                if not foreground() or not health():
                    xfce['error']='前台或 GPU 检查失败'
                results['xfce']=xfce
                print('XFCE',xfce)
            except (subprocess.SubprocessError,ValueError):
                results['xfce']={'error':'嵌套 XFCE 失败，请核对 Xephyr 临时包及窗口'}
        if hardware and virtual and health():
            try:
                check=cd+'python3 -B -c "import device,sys; sys.exit(not device.cool())" && '+xvfb+'workspace.py --probe'
                results['workspace']=json.loads(run(check,limit=32))
                if not health():
                    results['workspace']={'error':'AGX fault'}
            except (subprocess.SubprocessError,ValueError):
                results['workspace']={'error':'工作区检查失败，请检查启动器和 AGX 状态'}
                health()
        else:
            results['workspace']={'error':'缺少临时 Xvfb 或未通过 AGX 前置检查'}
        if report.workspace_ok(results['workspace']):
            def probe(name,command):
                if not health():
                    return False
                gate='python3 -B -c "import device,sys; sys.exit(not device.cool())" && '
                try:
                    results[name]=json.loads(run(cd+gate+command,limit=35))
                except (subprocess.SubprocessError,ValueError):
                    results[name]={'error':'probe_failed'}
                if not health():
                    results[name]['error']='AGX fault'
                    return False
                print(name,results[name])
                return results[name].get('error')!='probe_failed'

            # Isolated X11 copy and blend only. Leave the login compositor alone.
            for backend in ('cpu','agx'):
                prefix='~/.local/share/j210-gpu/gpu-session.py run python3 -B ' if backend=='agx' else ''
                if not probe('pixmap_'+backend,xvfb+prefix+'pixmap_probe.py '+backend):
                    break
            for target in ('texture','pbuffer','vao','vao_rebind'):
                for backend in ('cpu','agx'):
                    name='gles_'+target+'_'+backend
                    prefix='python3 -B ~/.local/share/j210-gpu/gpu-session.py run ' if backend=='agx' else ''
                    if not probe(name,prefix+'python3 -B gles_compare.py '+backend+' '+target):
                        break
                    if results[name].get('verified')!=120:
                        break
            for suffix,option in [('', ''),('_compose',' --compose'),('_detached',' --detached'),('_rebind',' --rebind'),
                                 ('_slot0',' --slot0'),('_slot1',' --slot1')]:
                for backend in ('cpu','agx'):
                    name='browser_'+backend+suffix
                    if not probe(name,xvfb+'browser_probe.py '+backend+option):
                        break
                    if not report.browser_ok(results[name],backend=='agx'):
                        break
        return report.save(result_path,results)
    finally:
        run('rm -rf -- '+tmp)


if __name__=='__main__':
    if sys.argv[1:] not in (['check'],['control'],['boot'],['online'],['workspace']):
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
    os.umask(0o077)
    base=install/('full-control' if sys.argv[1]=='control' else 'full-result')
    with base.with_suffix('.lock').open('a') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('已有测试在运行')
        if sys.argv[1]=='workspace':
            sys.exit(main('workspace'))
        # A failed connection must leave the last completed run intact.
        ssh=connect(sys.argv[1])
        path=base.with_suffix('.json')
        if path.exists():
            path.unlink()
        with base.with_suffix('.log').open('w') as result:
            sys.stdout = Tee()
            print('正在校验测试包并准备上传…',flush=True)
            sys.exit(main(sys.argv[1],path,ssh))
