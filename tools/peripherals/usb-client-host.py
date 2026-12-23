"""Wi-Fi SSH bring-up for J210 client-select USB Host. Does not reboot."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "full"))
import desktop

REMOTE = Path(__file__).with_name("usb-client-host-remote.py")


def main():
    if not REMOTE.is_file():
        raise SystemExit("缺少 USB Host 远程脚本")
    ssh = desktop.try_wifi()
    if not ssh:
        raise SystemExit("Wi-Fi SSH 不可用，未切换 Host。")
    verify = """set -- $SSH_CONNECTION
        test "$#" = 4 || exit 1
        for dev in /sys/class/net/*; do
            test -e "$dev/phy80211" || continue
            ip route get "$1" from "$3" | awk '{for(i=1;i<NF;i++) if($i=="dev") print $(i+1)}' | grep -Fxq "${dev##*/}" || continue
            ip -o addr show dev "${dev##*/}" | awk '{print $4}' | cut -d/ -f1 | grep -Fxq "$3" && exit 0
        done
        exit 1"""
    if subprocess.run(ssh + [verify], capture_output=True, timeout=8).returncode:
        raise SystemExit("未确认 SSH 走无线接口，未切换 Host。")
    copied = subprocess.run(
        ssh + ["cat > /tmp/j210-usb-client-host-remote.py"],
        input=REMOTE.read_bytes(),
        capture_output=True,
        timeout=10,
    )
    if copied.returncode:
        raise SystemExit("未能发送 USB Host 脚本。")
    password = desktop.password_bytes()
    result = subprocess.run(
        ssh + ["sudo -kS -p '' python3 -B /tmp/j210-usb-client-host-remote.py"],
        input=password,
        capture_output=True,
        timeout=60,
    )
    sys.stdout.write(result.stdout.decode())
    if result.returncode:
        err = result.stderr.decode()[-300:]
        raise SystemExit(err or "USB Host 切换失败，请经 Wi-Fi 复核。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
