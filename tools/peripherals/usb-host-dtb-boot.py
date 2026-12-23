"""Wait for Wi-Fi SSH after the USB Host DTB boot and observe root hubs. No writes."""
from pathlib import Path
import json
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'full'))
import desktop

OBSERVE = Path(__file__).with_name('usb-host-dtb-observe.py')
LIMIT = 180


def wait_wifi():
    deadline = time.monotonic() + LIMIT
    notice = 0
    while time.monotonic() < deadline:
        ssh = desktop.try_wifi()
        if ssh:
            print('J210 Wi-Fi SSH 已连接，机型验证通过。', flush=True)
            return ssh
        now = time.monotonic()
        if now >= notice:
            print(f'等待 Wi-Fi SSH（已等待 {int(LIMIT - (deadline - now))} 秒）', flush=True)
            notice = now + 5
        time.sleep(2)
    raise SystemExit('Wi-Fi SSH 超时。测试树已禁用 usbdev，不能改等 USB SSH。')


def main():
    if not OBSERVE.is_file():
        raise SystemExit('缺少只读观察脚本')
    ssh = wait_wifi()
    live = subprocess.run(
        ssh + ['tr -d "\\0" </proc/device-tree/soc/bus@239000000/usbdev@239100000/status; echo; '
               'tr -d "\\0" </proc/device-tree/soc/bus@239000000/ehci@239200000/status; echo; '
               'tr -d "\\0" </proc/device-tree/soc/bus@239000000/ohci@239300000/status'],
        capture_output=True, text=True, timeout=10)
    if live.returncode:
        raise SystemExit('无法读取运行设备树')
    usbdev, ehci, ohci = [line.strip() for line in live.stdout.splitlines()[:3]]
    print('live_usbdev', usbdev)
    print('live_ehci', ehci)
    print('live_ohci', ohci)
    source = OBSERVE.read_bytes()
    observed = subprocess.run(ssh + ['python3 -B - --once'], input=source,
                              capture_output=True, timeout=15)
    if observed.returncode:
        raise SystemExit(observed.stderr.decode()[-300:] or '观察脚本失败')
    info = json.loads(observed.stdout)
    print(json.dumps(info, sort_keys=True, ensure_ascii=False))
    ok = (usbdev == 'disabled' and ehci == 'okay' and ohci == 'okay'
          and info.get('hosts') == 2 and info.get('dwc2_bound') == 0
          and len(info.get('buses') or []) >= 2)
    if not ok:
        raise SystemExit('根 Hub 未确认。保留当前状态，不自动重试，不加载运行期主机模块。')
    print('USB Host DTB · 根 Hub 已出现。下游枚举未作为本轮通过条件。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
