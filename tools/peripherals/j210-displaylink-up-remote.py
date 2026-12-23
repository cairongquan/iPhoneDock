#!/usr/bin/env python3
"""Bring up J210 DisplayLink after USB Host. Run as root on the device."""
import os
import pwd
import shutil
import signal
import subprocess
import time
from pathlib import Path

EVDI_CANDIDATES = (
    Path("/home/tablet/j210-displaylink/evdi.ko"),
    Path("/lib/modules") / os.uname().release / "extra/evdi.ko",
    Path("/lib/modules") / os.uname().release / "updates/evdi.ko",
)
MANAGER = Path("/opt/displaylink/DisplayLinkManager")
HOLD = Path("/etc/X11/j210-displaylink-screen.conf")
ACTIVE = Path("/etc/X11/xorg.conf.d/21-displaylink-screen.conf")
EVDI_CONF = Path("/etc/X11/xorg.conf.d/20-evdi.conf")
HDMI_HOME = Path("/home/tablet/.config/j210-hdmi")
TABLET_CONFIG = Path("/home/tablet/.config")
XAUTH = Path("/home/tablet/.Xauthority")
HDMI_LOCALE = {
    "LANG": "zh_CN.UTF-8",
    "LANGUAGE": "zh_CN:zh",
    "GTK_IM_MODULE": "fcitx",
    "QT_IM_MODULE": "fcitx",
    "XMODIFIERS": "@im=fcitx",
    "INPUT_METHOD": "fcitx",
}
CONF_TEXT = """# Temporary dual-screen: internal simpledrm + DisplayLink EVDI.
Section "Device"
    Identifier "J210-FB"
    Driver "modesetting"
    Option "kmsdev" "/dev/dri/card0"
    Option "AccelMethod" "none"
EndSection

Section "Screen"
    Identifier "Screen0"
    Device "J210-FB"
    DefaultDepth 24
EndSection

Section "Device"
    Identifier "DL-6950"
    Driver "modesetting"
    Option "kmsdev" "/dev/dri/card2"
    Option "AccelMethod" "none"
EndSection

Section "Monitor"
    Identifier "DL-HDMI"
EndSection

Section "Screen"
    Identifier "DLScreen"
    Device "DL-6950"
    Monitor "DL-HDMI"
    DefaultDepth 24
    SubSection "Display"
        Depth 24
        Modes "1920x1080" "1280x720"
    EndSubSection
EndSection

Section "ServerLayout"
    Identifier "J210-DL"
    Screen 0 "Screen0"
    Screen 1 "DLScreen" RightOf "Screen0"
EndSection
"""
EVDI_TEXT = """# DisplayLink EVDI: software modesetting, no glamor.
Section "OutputClass"
    Identifier "DisplayLink"
    MatchDriver "evdi"
    Driver "modesetting"
    Option "AccelMethod" "none"
EndSection
"""


def run(cmd, check=True, env=None, timeout=30):
    return subprocess.run(cmd, check=check, env=env, timeout=timeout,
                          capture_output=True, text=True)


def module_loaded():
    return Path("/sys/module/evdi").is_dir()


def manager_running():
    result = subprocess.run(["pgrep", "-f", "/opt/displaylink/DisplayLinkManager"],
                            capture_output=True, text=True)
    return result.returncode == 0


def dock_present():
    result = subprocess.run(["lsusb"], capture_output=True, text=True)
    return "17e9:6000" in result.stdout


def hdmi_connected():
    for path in Path("/sys/class/drm").glob("card*-DVI-I-1/status"):
        if path.read_text().strip() == "connected":
            return True
    return False


def screen_count():
    env = os.environ.copy()
    env["DISPLAY"] = ":0"
    env["XAUTHORITY"] = str(XAUTH)
    result = subprocess.run(["xdpyinfo"], capture_output=True, text=True, env=env)
    for line in result.stdout.splitlines():
        if "number of screens:" in line:
            return int(line.split(":")[1].strip())
    return 0


def proc_env(proc):
    try:
        comm = (proc / "comm").read_text().strip()
        raw = (proc / "environ").read_bytes().split(b"\0")
    except (OSError, PermissionError):
        return None, {}
    env = {}
    for item in raw:
        if b"=" in item:
            key, value = item.split(b"=", 1)
            env[key.decode("utf-8", "replace")] = value.decode("utf-8", "replace")
    return comm, env


def hdmi_session_running():
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm == "xfce4-session" and env.get("DISPLAY") == ":0.1":
            return True
    return False


def hdmi_session_chinese():
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm == "xfce4-session" and env.get("DISPLAY") == ":0.1":
            return env.get("LANG") == "zh_CN.UTF-8" and env.get("GTK_IM_MODULE") == "fcitx"
    return False


def hdmi_fcitx_running():
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm == "fcitx5" and env.get("DISPLAY") == ":0.1":
            return True
    return False


def hdmi_user_cmd(user, extra):
    dbus = hdmi_dbus()
    cmd = ["sudo", "-u", "tablet", "env",
           "DISPLAY=:0.1", f"XAUTHORITY={XAUTH}", f"HOME={user.pw_dir}",
           f"XDG_CONFIG_HOME={HDMI_HOME}", f"XDG_RUNTIME_DIR=/run/user/{user.pw_uid}",
           "LANG=zh_CN.UTF-8", "LANGUAGE=zh_CN:zh",
           "GTK_IM_MODULE=fcitx", "QT_IM_MODULE=fcitx",
           "XMODIFIERS=@im=fcitx", "INPUT_METHOD=fcitx"]
    if dbus:
        cmd.append(f"DBUS_SESSION_BUS_ADDRESS={dbus}")
    cmd.extend(extra)
    return cmd


def hdmi_dbus():
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm == "xfce4-session" and env.get("DISPLAY") == ":0.1":
            return env.get("DBUS_SESSION_BUS_ADDRESS", "")
    return ""


def hdmi_proc_running(name):
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm == name and env.get("DISPLAY") == ":0.1":
            return True
    return False


def hdmi_wm_ready():
    env = os.environ.copy()
    env["DISPLAY"] = ":0.1"
    env["XAUTHORITY"] = str(XAUTH)
    result = subprocess.run(["xprop", "-root", "_NET_SUPPORTING_WM_CHECK"],
                            capture_output=True, text=True, env=env)
    if "window id" not in result.stdout:
        return False
    window = result.stdout.strip().split()[-1]
    named = subprocess.run(["xprop", "-id", window, "WM_NAME"],
                           capture_output=True, text=True, env=env)
    return named.returncode == 0 and "xfwm4" in named.stdout.lower()


def hdmi_desktop_ready():
    return (hdmi_session_chinese() and hdmi_fcitx_running()
            and hdmi_wm_ready() and hdmi_proc_running("xfdesktop")
            and hdmi_proc_running("xfce4-panel"))


def hdmi_display_pids():
    pids = []
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        comm, env = proc_env(proc)
        if comm and env.get("DISPLAY") == ":0.1":
            pids.append(int(proc.name))
    return pids


def prepare_hdmi_home(user):
    HDMI_HOME.mkdir(parents=True, exist_ok=True)
    autostart = HDMI_HOME / "autostart"
    autostart.mkdir(parents=True, exist_ok=True)
    src_desktop = TABLET_CONFIG / "autostart" / "fcitx5.desktop"
    if src_desktop.is_file():
        shutil.copy2(src_desktop, autostart / "fcitx5.desktop")
    src_fcitx = TABLET_CONFIG / "fcitx5"
    dst_fcitx = HDMI_HOME / "fcitx5"
    if src_fcitx.is_dir() and not dst_fcitx.exists():
        shutil.copytree(src_fcitx, dst_fcitx)
    for path in (HDMI_HOME, autostart, dst_fcitx):
        if path.exists():
            os.chown(path, user.pw_uid, user.pw_gid)
            if path.is_dir():
                for child in path.rglob("*"):
                    os.chown(child, user.pw_uid, user.pw_gid)


def stop_hdmi_session():
    pids = hdmi_display_pids()
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        if not hdmi_display_pids():
            print("hdmi_session_stopped")
            return
        time.sleep(0.3)
    for pid in hdmi_display_pids():
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    time.sleep(0.5)
    print("hdmi_session_stopped")


def tablet_env(display):
    user = pwd.getpwnam("tablet")
    env = os.environ.copy()
    env.update({
        "DISPLAY": display,
        "XAUTHORITY": str(XAUTH),
        "HOME": user.pw_dir,
        "USER": "tablet",
        "LOGNAME": "tablet",
        "XDG_RUNTIME_DIR": f"/run/user/{user.pw_uid}",
    })
    return env, user


def load_evdi():
    if module_loaded():
        print("evdi_already_loaded")
        return
    for candidate in EVDI_CANDIDATES:
        if candidate.is_file():
            run(["insmod", str(candidate)])
            print("evdi_loaded", candidate)
            return
    raise SystemExit("缺少 evdi.ko，未启动 DisplayLink。")


def start_manager():
    if manager_running():
        print("displaylink_manager_already_running")
        return
    if not MANAGER.is_file():
        raise SystemExit("缺少 /opt/displaylink/DisplayLinkManager。")
    log = Path("/var/log/displaylink")
    log.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([str(MANAGER)], cwd=str(MANAGER.parent),
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        if manager_running():
            print("displaylink_manager_started")
            return
        time.sleep(0.5)
    raise SystemExit("DisplayLinkManager 未能保持运行。")


def wait_hdmi(limit=25):
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        if hdmi_connected():
            print("hdmi_connected")
            return True
        time.sleep(1)
    return False


def install_xorg():
    EVDI_CONF.write_text(EVDI_TEXT)
    HOLD.write_text(CONF_TEXT)
    ACTIVE.write_text(CONF_TEXT)
    print("xorg_dual_screen_installed")


def park_xorg():
    HOLD.write_text(CONF_TEXT)
    if ACTIVE.exists():
        ACTIVE.unlink()
        print("dual_screen_conf_parked")


def restart_lightdm():
    print("restart_lightdm_for_dual_screen")
    run(["systemctl", "restart", "lightdm"], timeout=40)
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        if Path("/tmp/.X11-unix/X0").exists() and screen_count() >= 1:
            if screen_count() >= 2 or not hdmi_connected():
                print("lightdm_ready", "screens", screen_count())
                return
        time.sleep(1)
    raise SystemExit("LightDM 重启后桌面未就绪。")


def set_hdmi_mode():
    env, user = tablet_env(":0.1")
    run(["sudo", "-u", "tablet", "env", f"DISPLAY=:0.1", f"XAUTHORITY={XAUTH}",
         "xrandr", "--output", "DVI-I-1", "--mode", "1920x1080", "--rate", "60.00"],
        check=False, timeout=15)
    print("hdmi_mode_requested_1920x1080")


def start_hdmi_session():
    env, user = tablet_env(":0.1")
    prepare_hdmi_home(user)
    if hdmi_desktop_ready():
        print("hdmi_xfce_already_running")
        return
    if hdmi_session_running() or hdmi_display_pids():
        stop_hdmi_session()
    env["XDG_CONFIG_HOME"] = str(HDMI_HOME)
    env.update(HDMI_LOCALE)
    log = Path("/tmp/j210-dl-xfce-hdmi.log")
    subprocess.Popen(
        ["sudo", "-u", "tablet", "env",
         "DISPLAY=:0.1", f"XAUTHORITY={XAUTH}", f"HOME={user.pw_dir}",
         f"XDG_CONFIG_HOME={HDMI_HOME}", f"XDG_RUNTIME_DIR=/run/user/{user.pw_uid}",
         "LANG=zh_CN.UTF-8", "LANGUAGE=zh_CN:zh",
         "GTK_IM_MODULE=fcitx", "QT_IM_MODULE=fcitx",
         "XMODIFIERS=@im=fcitx", "INPUT_METHOD=fcitx",
         "dbus-launch", "--exit-with-session", "xfce4-session"],
        stdout=log.open("a"), stderr=subprocess.STDOUT)
    for _ in range(20):
        if hdmi_session_running():
            break
        time.sleep(0.5)
    else:
        raise SystemExit("外屏 XFCE 未能启动。")
    if not hdmi_fcitx_running():
        subprocess.Popen(hdmi_user_cmd(user, ["fcitx5", "-d"]),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(20):
            if hdmi_fcitx_running():
                break
            time.sleep(0.3)
    if hdmi_fcitx_running():
        subprocess.run(hdmi_user_cmd(user, ["fcitx5-remote", "-s", "pinyin"]),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    if not hdmi_wm_ready():
        internal = pwd.getpwnam("tablet")
        subprocess.Popen(
            ["sudo", "-u", "tablet", "env",
             "DISPLAY=:0", f"XAUTHORITY={XAUTH}", f"HOME={internal.pw_dir}",
             "XDG_CONFIG_HOME=/home/tablet/.config",
             f"XDG_RUNTIME_DIR=/run/user/{internal.pw_uid}",
             "LANG=zh_CN.UTF-8", "LANGUAGE=zh_CN:zh",
             "GTK_IM_MODULE=fcitx", "QT_IM_MODULE=fcitx",
             "XMODIFIERS=@im=fcitx", "INPUT_METHOD=fcitx",
             "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus",
             "xfwm4", "--replace"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(20):
            if hdmi_wm_ready():
                break
            time.sleep(0.3)
    if not hdmi_proc_running("xfdesktop"):
        subprocess.Popen(hdmi_user_cmd(user, ["xfdesktop"]),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(30):
            if hdmi_proc_running("xfdesktop"):
                break
            time.sleep(0.5)
    if not hdmi_desktop_ready():
        raise SystemExit("外屏中文桌面或输入法未能启动。")
    print("hdmi_xfce_started")


def main():
    if os.geteuid() != 0:
        raise SystemExit("需要 root 才能拉起 DisplayLink。")
    load_evdi()
    start_manager()
    if not dock_present():
        if ACTIVE.exists():
            ACTIVE.unlink()
            print("dock_absent_removed_dual_screen_conf")
        print("displaylink_dock_absent")
        return
    if not wait_hdmi():
        raise SystemExit("图形坞已枚举，但 HDMI 连接器未就绪。")
    install_xorg()
    if screen_count() < 2:
        restart_lightdm()
    if screen_count() < 2:
        raise SystemExit("双屏 X 布局未起来。")
    set_hdmi_mode()
    start_hdmi_session()
    park_xorg()
    print("displaylink_ready", "screens", screen_count())


if __name__ == "__main__":
    main()
