"""Wait for Wi-Fi SSH after the client-select kernel boot. Observe delayed hosts."""
from pathlib import Path
import json
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'full'))
import desktop

OBSERVE = Path(__file__).with_name('usb-client-observe.py')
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
    source = OBSERVE.read_bytes()
    observed = subprocess.run(ssh + ['python3 -B -'], input=source,
                              capture_output=True, timeout=15)
    if observed.returncode:
        raise SystemExit(observed.stderr.decode()[-300:] or '观察脚本失败')
    info = json.loads(observed.stdout)
    print(json.dumps(info, sort_keys=True, ensure_ascii=False))
    ok = (info.get('usbdev') == 'disabled' and info.get('ehci') == 'missing'
          and info.get('ohci') == 'missing' and info.get('hosts') == 0
          and info.get('dwc2_bound') == 0 and info.get('client') == '1'
          and info.get('release') == '7.3.0-rc1-orchard-apple-16k')
    if not ok:
        raise SystemExit('延迟主机树或 client 接口未确认。保留当前状态，不自动重试。')
    print('USB client 内核已启动。主机节点尚未发布。client 仍为默认 1。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
