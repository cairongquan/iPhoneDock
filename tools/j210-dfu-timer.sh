#!/bin/zsh
# J210 / iPad mini 5 DFU 按键计时。只在屏幕上提示何时按下、何时松开，不朗读，不向设备发送命令。
set -euo pipefail

MODE=standard
DRY=0

usage() {
  cat <<'EOF'
用法:
  tools/j210-dfu-timer.sh              标准 DFU：Home+电源 10 秒，再只按 Home 10 秒
  tools/j210-dfu-timer.sh --plug       备用：先按住 Home，再插线，继续按住 15 秒
  tools/j210-dfu-timer.sh --dry-run    只打印提示，不计时

开始前:
  1. iPad 先接到这台 Mac，不要接到引导板
  2. 屏幕应是恢复模式线缆画面，或已准备好从黑屏开始
  3. Mac 若弹出更新或还原，点取消
  4. 保护壳不要挡住 Home 键
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --plug) MODE=plug ;;
    --dry-run) DRY=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $1" >&2; usage; exit 2 ;;
  esac
  shift
done

show() {
  printf '\n%s\n' "$1"
}

hold() {
  local seconds="$1"
  local label="$2"
  show "$label"
  local i
  for (( i = seconds; i >= 1; i-- )); do
    printf '  %2d  %s\n' "$i" "$label"
    if [[ "$DRY" -eq 0 ]]; then
      sleep 1
    fi
  done
}

banner() {
  printf '\n======== J210 DFU 计时 ========\n'
  printf '这个脚本只在屏幕上报时，不会朗读，也不会启动系统或还原。\n'
  printf 'iPad 先接到这台 Mac。不要接到引导板。\n'
  printf 'Mac 若弹出更新或还原，点取消。\n'
}

finish_check() {
  show "计时结束。先不要再按键。看屏幕是不是全黑。"
  printf '\n成功时屏幕应全黑，没有线缆画面，也没有 Apple 标志。\n'
  printf '然后告诉操作的人，由 Mac 核对是不是 DFU。\n'
}

banner

if [[ "$MODE" == plug ]]; then
  show "备用方法。先拔掉 iPad 的线。"
  hold 5 "准备，五秒后开始按住 Home"
  show "现在按住 Home 键，不要松。"
  show "按住 Home 的同时，把线插回这台 Mac。"
  hold 15 "继续按住 Home，不要松"
  show "现在松开 Home。"
else
  hold 8 "准备。屏幕对着恢复画面。八秒后同时按下"
  show "现在同时按住 Home 键和顶部电源键。两键都不要松。"
  hold 10 "继续同时按住 Home 和电源，不要松"
  show "现在只松开电源键。Home 键继续按住，不要松。"
  hold 10 "继续按住 Home，不要松"
  show "现在松开 Home。"
fi

hold 3 "等待，不要按键"
finish_check
