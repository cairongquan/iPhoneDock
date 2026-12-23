"""Host-side J210 daily startup. No test bundle, playback or interactive prompts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import tempfile
import run
import report

WIFI = Path('diagnostics/j210-ssh/wifi-target')
HOST_KO = '/home/tablet/j210-host/mod/j210-usb-host.ko'
SWITCH = Path('tools/peripherals/j210-host-switch.py')


def preflight():
    if not (run.key.is_file() and run.known.is_file()):
        raise SystemExit('缺少本机 J210 SSH 密钥或主机记录，未启动。')
    if not Path('tools/full/xfwm-session.sh').is_file():
        raise SystemExit('缺少 XFWM4 会话检查脚本，未启动。')
    for name in ('login_probe','launcher_probe','media_status'):
        if not Path('tools/full',name+'.py').is_file():
            raise SystemExit('缺少桌面检查文件，未启动。')


def describe(data):
    media=data['media']
    if media.get('unsafe_cmdline') is not False or media.get('unsafe_module') not in ('off','unloaded'):
        print('无法确认扬声器保护开关安全，禁止试音。')
        return 3
    print(f"内放未就绪 · MAX98728 驱动匹配 {media['max98728_bound']}/2，未验证反馈限幅和播放。")
    if data.get('sink')=='null':
        print('当前默认音频输出为空设备。')
    if not data.get('foreground'):
        print('系统已连接，桌面暂未在前台。保留当前会话。')
        return 3
    links=data['links']
    valid=(links.get('launchers',0)>0 and all(links.get(k)==0 for k in ('empty','missing','unresolved')))
    print('桌面应用 GL ·',data['gl'])
    if data.get('xfwm')=='glx-upload':
        print('XFWM4 · A12 GLX 输出，XRender 合成，XPresent 为回退设置')
    elif data.get('xfwm')=='low-latency':
        print('XFWM4 · 当前会话低延迟合成，可能撕裂，保存设置仍为 XPresent')
    elif data['compositor']=='xpresent':
        print('XFWM4 · 桌面配置为 XPresent，未检测到实验性 GLX 上传')
    else:
        print('XFWM4 · 桌面合成设置未确认')
    print('面板启动器 ·',links.get('launchers',0),'项关联正常' if valid else '项，关联待检查')
    if data['gl']!='A12' or not valid or data['compositor']!='xpresent':
        print('桌面状态未完全确认，保留当前会话。')
        return 3
    print('桌面已就绪，可以使用。')
    return 0


def password_bytes():
    path=run.install/'password'
    if not path.is_file():
        raise SystemExit('缺少本机 sudo 口令文件，未切换 USB Host。')
    data=path.read_bytes().splitlines()[0]+b'\n'
    if not data.strip():
        raise SystemExit('本机 sudo 口令为空，未切换 USB Host。')
    return data


def ssh_base(target):
    return ['ssh','-F','/dev/null','-i',str(run.key),'-oBatchMode=yes','-oIdentitiesOnly=yes',
            '-oStrictHostKeyChecking=yes','-oUserKnownHostsFile='+str(run.known),
            '-oHostKeyAlias=172.16.42.1','-oConnectTimeout=4','tablet@'+target]


def j210(ssh):
    try:
        return subprocess.run(ssh+['grep -aq apple,j210 /proc/device-tree/compatible'],
                              capture_output=True,timeout=6).returncode==0
    except (OSError,subprocess.TimeoutExpired):
        return False


def wifi_target():
    if not WIFI.is_file():
        return None
    value=WIFI.read_text().strip()
    if not value or any(ch in value for ch in ' \t\r/@'):
        return None
    return value


def try_usb():
    try:
        probe=subprocess.run(['sh','tools/full/usb'],capture_output=True,text=True,timeout=5)
    except (OSError,subprocess.TimeoutExpired):
        return None
    if probe.returncode:
        return None
    target=probe.stdout.strip()
    if not target:
        return None
    ssh=ssh_base(target)
    return ssh if j210(ssh) else None


def try_wifi():
    target=wifi_target()
    if not target:
        return None
    ssh=ssh_base(target)
    return ssh if j210(ssh) else None


def connect_desktop(cold):
    if cold:
        return run.connect('boot')
    print('正在检查 Debian USB 网卡和 Wi-Fi SSH…',flush=True)
    ssh=try_usb() or try_wifi()
    if ssh:
        print('J210 SSH 已连接，机型验证通过。',flush=True)
        return ssh
    raise SystemExit('未能通过 USB 或 Wi-Fi 连接已启动的 J210，未启动 DFU。')


def reachable():
    return 0 if try_usb() or try_wifi() else 1


def enable_usb_host(ssh):
    if not SWITCH.is_file():
        raise SystemExit('缺少 USB Host 切换脚本，未切换。')
    password=password_bytes()
    def sudo(cmd,data=b'',limit=20):
        result=subprocess.run(ssh+["sudo -S -p '' "+cmd],input=password+data,
                              capture_output=True,timeout=limit)
        if result.returncode:
            err=(result.stderr or result.stdout).decode()[-400:].strip()
            raise SystemExit('USB Host 切换失败：'+(err or cmd))
        return result.stdout.decode()
    loaded=subprocess.run(ssh+['test -r /sys/kernel/j210_usb_host/role'],
                          capture_output=True,timeout=8)
    if loaded.returncode:
        exists=subprocess.run(ssh+['test -f '+HOST_KO],capture_output=True,timeout=8)
        if exists.returncode:
            raise SystemExit('设备上没有 j210-usb-host.ko，未切换 USB Host。')
        sudo('insmod '+HOST_KO)
    status=subprocess.run(ssh+['cat /sys/kernel/j210_usb_host/status'],
                          capture_output=True,timeout=8)
    text=status.stdout.decode()
    if 'role=host' in text:
        print('USB Host · 已是 host')
        if text.strip():
            print(text.strip())
        return
    out=sudo('python3 -B - host',SWITCH.read_bytes(),25)
    print('USB Host · 已切换')
    if out.strip():
        print(out.strip())


def inspect(ssh,cold):
    def remote(cmd,source=b'',limit=8):
        return subprocess.run(ssh+[cmd],input=source,capture_output=True,
                              timeout=limit,check=True).stdout.decode().strip()
    def probe(name):
        return remote('python3 -B -',Path('tools/full',name+'.py').read_bytes(),30)
    media=json.loads(probe('media_status'))
    data={'media':media,'foreground':False,'time':int(time.time())}
    def active():
        return report.active(remote('s=$(loginctl show-seat seat0 -p ActiveSession --value) && '
                'test -n "$s" && loginctl show-session "$s" -p Type -p Class -p Display -p Active -p LockedHint || true'))
    for attempt in range(46 if cold else 1):
        if attempt:
            time.sleep(2)
        if active():
            break
    else:
        return data
    data['sink']=remote('export XDG_RUNTIME_DIR=/run/user/$(id -u); '
                        'case "$(pactl get-default-sink 2>/dev/null)" in '
                        'auto_null) echo null;; "") echo unknown;; *) echo other;; esac')
    data['gl']=probe('login_probe')
    if not active():
        return data
    data['links']=json.loads(probe('launcher_probe'))
    mode=remote('export DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/$(id -u); '
                'export DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus; '
                'test "$(xfconf-query -c xfwm4 -p /general/use_compositing)" = true && '
                'xfconf-query -c xfwm4 -p /general/vblank_mode || echo unknown')
    data['compositor']='xpresent' if mode=='xpresent' else 'unconfirmed'
    if data['gl']=='A12' and mode=='xpresent' and active():
        script=Path('tools/full/xfwm-session.sh').read_bytes()
        output=remote('sh -s -- '+('boot' if cold else 'online'),script,28)
        data['xfwm']=output if output in ('glx-upload','low-latency') else 'unconfirmed'
    data['foreground']=active()
    return data


def main(mode):
    preflight()
    if mode=='check':
        return 0
    if mode=='reachable':
        return reachable()
    os.umask(0o077)
    if mode in ('off','xpresent'):
        ssh=connect_desktop(False)
        current=inspect(ssh,False)
        if not current['foreground'] or current.get('compositor')!='xpresent':
            raise SystemExit('桌面未就绪，未切换。')
        script=Path('tools/full/xfwm-latency.sh').read_bytes()
        subprocess.run(ssh+['sh -s -- '+mode],input=script,timeout=18,check=True)
        return describe(inspect(ssh,False))
    cold=mode=='boot'
    ssh=connect_desktop(cold)
    data=inspect(ssh,cold)
    path=run.install/'desktop.json'
    with tempfile.NamedTemporaryFile(dir=run.install,mode='w',delete=False) as tmp:
        json.dump(data,tmp)
    Path(tmp.name).replace(path)
    rc=describe(data)
    enable_usb_host(ssh)
    return rc


if __name__=='__main__':
    if sys.argv[1:] not in (['boot'],['online'],['check'],['reachable'],['off'],['xpresent'],['direct']):
        raise SystemExit(2)
    try:
        sys.exit(main(sys.argv[1]))
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        sys.exit('未能确认桌面状态，未尝试重启或切换音频。')
