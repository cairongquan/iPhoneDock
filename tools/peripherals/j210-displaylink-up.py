"""Wi-Fi SSH bring-up for J210 DisplayLink after USB Host. Does not reboot."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "full"))
import desktop

REMOTE = Path(__file__).with_name("j210-displaylink-up-remote.py")


def main():
    if not REMOTE.is_file():
        raise SystemExit("缺少 DisplayLink 远程脚本")
    ssh = desktop.try_wifi()
    if not ssh:
        raise SystemExit("Wi-Fi SSH 不可用，未启动 DisplayLink。")
    copied = subprocess.run(
        ssh + ["cat > /tmp/j210-displaylink-up-remote.py"],
        input=REMOTE.read_bytes(),
        capture_output=True,
        timeout=10,
    )
    if copied.returncode:
        raise SystemExit("未能发送 DisplayLink 脚本。")
    password = desktop.password_bytes()
    result = subprocess.run(
        ssh + ["sudo -kS -p '' python3 -B /tmp/j210-displaylink-up-remote.py"],
        input=password,
        capture_output=True,
        timeout=180,
    )
    sys.stdout.write(result.stdout.decode())
    if result.returncode:
        err = result.stderr.decode()[-400:]
        raise SystemExit(err or "DisplayLink 启动失败，请经 Wi-Fi 复核。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
