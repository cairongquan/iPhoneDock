"""Host-side J210 daily startup. No test bundle, playback or interactive prompts."""
import json
import os
import shlex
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
CLIENT_OBSERVE = Path('tools/peripherals/usb-client-observe.py')
CLIENT_HOST = Path('tools/peripherals/usb-client-host.py')
DISPLAYLINK_UP = Path('tools/peripherals/j210-displaylink-up.py')


def preflight():
    if not (run.key.is_file() and run.known.is_file()):
        raise SystemExit('缺少本机 J210 SSH 密钥或主机记录，未启动。')
    if not Path('tools/full/xfwm-session.sh').is_file():
        raise SystemExit('缺少 XFWM4 会话检查脚本，未启动。')
    for name in ('login_probe','launcher_probe','media_status'):
        if not Path('tools/full',name+'.py').is_file():
            raise SystemExit('缺少桌面检查文件，未启动。')
    if not CLIENT_OBSERVE.is_file() or not CLIENT_HOST.is_file() or not Path('tools/peripherals/usb-client-host-remote.py').is_file():
        raise SystemExit('缺少 USB Host 启动文件，未启动。')
    if not DISPLAYLINK_UP.is_file() or not Path('tools/peripherals/j210-displaylink-up-remote.py').is_file():
        raise SystemExit('缺少 DisplayLink 启动文件，未启动。')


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
    elif data['compositor']=='direct':
        print('XFWM4 · 直接显示窗口，桌面合成已关闭，拖动保留窗口内容')
    elif data['compositor']=='xpresent':
        print('XFWM4 · 桌面配置为 XPresent，未检测到实验性 GLX 上传')
    else:
        print('XFWM4 · 桌面合成设置未确认')
    print('面板启动器 ·',links.get('launchers',0),'项关联正常' if valid else '项，关联待检查')
    if data['gl']!='A12' or not valid or data['compositor'] not in ('xpresent','direct'):
        print('桌面状态未完全确认，保留当前会话。')
        return 3
    print('桌面已就绪，可以使用。')
    return 0


def password_bytes():
    path=run.install/'password'
    if not path.is_file():
        raise SystemExit('缺少本机 sudo 口令文件，未切换 USB Host。')
    data=path.read_bytes().partition(b'\n')[0].rstrip(b'\r')+b'\n'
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


def wait_wifi(limit=180):
    deadline=time.monotonic()+limit
    notice=0
    print('测试树已禁用 usbdev。等待 Wi-Fi SSH…',flush=True)
    while time.monotonic()<deadline:
        ssh=try_wifi()
        if ssh:
            print('J210 Wi-Fi SSH 已连接，机型验证通过。',flush=True)
            return ssh
        now=time.monotonic()
        if now>=notice:
            print(f'等待 Wi-Fi SSH（已等待 {int(limit-(deadline-now))} 秒）',flush=True)
            notice=now+5
        time.sleep(2)
    raise SystemExit('Wi-Fi SSH 超时。当前入口已禁用 usbdev，不能改等 USB SSH。')


def connect_desktop(cold):
    if cold:
        return wait_wifi()
    print('正在检查 Debian USB 网卡和 Wi-Fi SSH…',flush=True)
    ssh=try_usb() or try_wifi()
    if ssh:
        print('J210 SSH 已连接，机型验证通过。',flush=True)
        return ssh
    raise SystemExit('未能通过 USB 或 Wi-Fi 连接已启动的 J210，未启动 DFU。')


def reachable():
    return 0 if try_usb() or try_wifi() else 1


def host_snapshot(ssh):
    source=Path('tools/peripherals/host-observe.py').read_bytes()
    result=subprocess.run(ssh+['python3 -B - --once'],input=source,capture_output=True,
                          check=True,timeout=8)
    return json.loads(result.stdout)


def show_host(info):
    fields=info['status'].split()
    if not {'role=host','dwc2_bound=0','hosts=11'}.issubset(fields) or info['hosts']!=2:
        raise SystemExit('USB Host 绑定未确认，请经 Wi-Fi 复核控制器。')
    request={'1':'已请求开启','0':'未请求开启'}.get(info['accessory_request'],'未知或模块未加载')
    print('USB Host · EHCI/OHCI 已绑定，附件供电',request,'（未测电压）')
    print('根端口',info['ports'],'下游 USB 设备数',info['downstream'],'接口',info['interfaces'])


def delayed_usb_client(ssh):
    if not CLIENT_OBSERVE.is_file():
        return False
    result=subprocess.run(ssh+['python3 -B -'],input=CLIENT_OBSERVE.read_bytes(),
                          capture_output=True,timeout=15)
    if result.returncode:
        return False
    info=json.loads(result.stdout)
    return info.get('usbdev')=='disabled' and info.get('client') not in (None,'unavailable')


def enable_displaylink():
    if not DISPLAYLINK_UP.is_file():
        raise SystemExit('缺少 DisplayLink 启动脚本。')
    result=subprocess.run(['/usr/bin/python3','-Bu',str(DISPLAYLINK_UP)])
    if result.returncode:
        raise SystemExit('DisplayLink 启动失败，请经 Wi-Fi 复核外屏。')


def enable_usb_host():
    ssh=try_wifi()
    if not ssh:
        raise SystemExit('Wi-Fi SSH 不可用，保留 USB 网卡，未切换 Host。')
    # Confirm that this SSH session actually terminates on a wireless address.
    verify="""set -- $SSH_CONNECTION
        test "$#" = 4 || exit 1
        for dev in /sys/class/net/*; do
            test -e "$dev/phy80211" || continue
            ip route get "$1" from "$3" | awk '{for(i=1;i<NF;i++) if($i=="dev") print $(i+1)}' | grep -Fxq "${dev##*/}" || continue
            ip -o addr show dev "${dev##*/}" | awk '{print $4}' | cut -d/ -f1 | grep -Fxq "$3" && exit 0
        done
        exit 1"""
    if subprocess.run(ssh+[verify],capture_output=True,timeout=8).returncode:
        raise SystemExit('未确认 SSH 走无线接口，未切换 Host。')
    delayed=delayed_usb_client(ssh)
    usbdev=subprocess.run(ssh+['cat /sys/firmware/devicetree/base/soc/bus@239000000/usbdev@239100000/status'],
                          capture_output=True,timeout=8)
    if b'disabled' in usbdev.stdout:
        if not delayed:
            raise SystemExit('延迟主机树已生效，但 client 接口不可用，未加载旧主机模块。')
        result=subprocess.run(['/usr/bin/python3','-Bu',str(CLIENT_HOST)])
        if result.returncode:
            raise SystemExit('USB Host 切换失败，请经 Wi-Fi 复核。')
        return
    info=host_snapshot(ssh)
    if 'role=host' in info['status'].split():
        show_host(info)
        return
    if not SWITCH.is_file():
        raise SystemExit('缺少 USB Host 切换脚本，未切换。')
    password=password_bytes()
    def sudo(cmd):
        result=subprocess.run(ssh+["sudo -kS -p '' "+cmd],input=password,
                              capture_output=True,timeout=25)
        if result.returncode:
            raise SystemExit('USB Host 切换失败，请经 Wi-Fi 复核角色。')
    if info['status']=='unavailable':
        sudo('insmod '+HOST_KO)
        info=host_snapshot(ssh)
    if 'role=device' not in info['status'].split():
        raise SystemExit('USB 角色不明，未解绑 DWC2。')
    sudo('python3 -B -c '+shlex.quote(SWITCH.read_text())+' host')
    show_host(host_snapshot(ssh))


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
                'case "$(xfconf-query -c xfwm4 -p /general/use_compositing)" in '
                'true) xfconf-query -c xfwm4 -p /general/vblank_mode || echo unknown;; '
                'false) pgrep -u "$(id -u)" -x xfwm4 >/dev/null && echo direct || echo unknown;; '
                '*) echo unknown;; esac')
    data['compositor']=mode if mode in ('xpresent','direct') else 'unconfirmed'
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
    if mode=='host-status':
        print(json.dumps(host_snapshot(connect_desktop(False)),sort_keys=True))
        return 0
    if mode=='reachable':
        return reachable()
    os.umask(0o077)
    if mode in ('off','xpresent','direct'):
        ssh=connect_desktop(False)
        current=inspect(ssh,False)
        if not current['foreground'] or current.get('compositor') not in ('xpresent','direct'):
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
    if not rc:
        enable_usb_host()
        enable_displaylink()
    return rc


if __name__=='__main__':
    if sys.argv[1:] not in (['boot'],['online'],['check'],['reachable'],['host-status'],['off'],['xpresent'],['direct']):
        raise SystemExit(2)
    try:
        sys.exit(main(sys.argv[1]))
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        sys.exit('未能确认桌面状态，未尝试重启或切换音频。')
