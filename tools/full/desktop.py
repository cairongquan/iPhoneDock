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
    os.umask(0o077)
    if mode in ('off','xpresent'):
        ssh=run.connect('online')
        current=inspect(ssh,False)
        if not current['foreground'] or current.get('compositor')!='xpresent':
            raise SystemExit('桌面未就绪，未切换。')
        script=Path('tools/full/xfwm-latency.sh').read_bytes()
        subprocess.run(ssh+['sh -s -- '+mode],input=script,timeout=18,check=True)
        return describe(inspect(ssh,False))
    cold=mode=='boot'
    data=inspect(run.connect('boot' if cold else 'online'),cold)
    path=run.install/'desktop.json'
    with tempfile.NamedTemporaryFile(dir=run.install,mode='w',delete=False) as tmp:
        json.dump(data,tmp)
    Path(tmp.name).replace(path)
    return describe(data)


if __name__=='__main__':
    if sys.argv[1:] not in (['boot'],['online'],['check'],['off'],['xpresent']):
        raise SystemExit(2)
    try:
        sys.exit(main(sys.argv[1]))
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        sys.exit('未能确认桌面状态，未尝试重启或切换音频。')
