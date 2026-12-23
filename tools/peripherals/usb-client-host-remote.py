"""Bring up J210 USB Host on the client-select kernel. No USB_CTL=3, no serials."""
from hashlib import sha256
from pathlib import Path
import ctypes
import fcntl
import os
import subprocess
import sys
import time

I2C_RDWR = 0x0707
I2C_M_RD = 0x0001
ADDR = 0x1A
SETTLE = 0.005
CLIENT = Path("/sys/devices/platform/soc/239000000.bus/client")
CLIENT_FLAT = Path("/sys/devices/platform/239000000.bus/client")
USBDEV = Path("/sys/firmware/devicetree/base/soc/bus@239000000/usbdev@239100000/status")
NODES = Path("/sys/kernel/j210_usb_host_nodes/status")
ACC = Path("/sys/kernel/j210_acc_pwr/control")
I2C3 = Path("/sys/kernel/j210_i2c3/status")
MODULES = {
    "i2c3": (
        "303e29bf48759b2ab31bc63028c68b5f7549696b866f39ab73f3fb3b7e42c086",
        (
            "/home/tablet/j210-host/client-288/j210-i2c3-enable.ko",
            "/home/tablet/j210-host/i2c3-288/j210-i2c3-enable.ko",
        ),
    ),
    "acc": (
        "0b58bb93c0fc09da77737a3d5ebdfa314dc1e242ff2bf4ec715d8965a80a5e18",
        (
            "/home/tablet/j210-host/client-288/j210-acc-pwr.ko",
            "/home/tablet/j210-host/acc-288/j210-acc-pwr.ko",
        ),
    ),
    "nodes": (
        "e385c8468f5fbd120f62980f155cdbecd1ed7d63f062c8a84c170f71af077834",
        (
            "/home/tablet/j210-host/client-288/j210-usb-host-nodes.ko",
            "/home/tablet/j210-host/nodes-289/j210-usb-host-nodes.ko",
        ),
    ),
}


class I2CMsg(ctypes.Structure):
    _fields_ = [
        ("addr", ctypes.c_uint16),
        ("flags", ctypes.c_uint16),
        ("len", ctypes.c_uint16),
        ("buf", ctypes.POINTER(ctypes.c_uint8)),
    ]


class I2CRdwr(ctypes.Structure):
    _fields_ = [("msgs", ctypes.POINTER(I2CMsg)), ("nmsgs", ctypes.c_uint32)]


def write_sysfs(path, value):
    fd = os.open(str(path), os.O_WRONLY)
    try:
        os.write(fd, (value + "\n").encode())
    finally:
        os.close(fd)


def val(path):
    try:
        return path.read_text().strip().split("\0", 1)[0]
    except OSError:
        return "unavailable"


def client_path():
    if CLIENT.is_file():
        return CLIENT
    if CLIENT_FLAT.is_file():
        return CLIENT_FLAT
    raise SystemExit("缺少 client 接口")


def find_bus():
    root = Path("/sys/bus/i2c/devices")
    for adapter in sorted(root.glob("i2c-*")):
        of_node = adapter / "of_node"
        name = (adapter / "name").read_text().strip() if (adapter / "name").exists() else ""
        target = os.path.realpath(of_node) if of_node.exists() else ""
        if "23501c000" in target or "23501c000" in name:
            return adapter.name.split("-", 1)[1]
    raise SystemExit("i2c3 adapter not found")


def ensure_i2c_dev(bus):
    node = Path("/dev/i2c-" + bus)
    if node.exists():
        return
    subprocess.run(["modprobe", "i2c-dev"], check=False)
    if not node.exists():
        raise SystemExit("缺少 /dev/i2c-" + bus)


def xfer(fd, msgs):
    fcntl.ioctl(fd, I2C_RDWR, I2CRdwr(msgs, len(msgs)))


def read_reg(fd, reg, n=1):
    wbuf = (ctypes.c_uint8 * 1)(reg)
    rbuf = (ctypes.c_uint8 * n)()
    msgs = (I2CMsg * 2)()
    msgs[0].addr = ADDR
    msgs[0].flags = 0
    msgs[0].len = 1
    msgs[0].buf = wbuf
    msgs[1].addr = ADDR
    msgs[1].flags = I2C_M_RD
    msgs[1].len = n
    msgs[1].buf = rbuf
    xfer(fd, msgs)
    return bytes(rbuf)


def write_reg(fd, reg, value):
    wbuf = (ctypes.c_uint8 * 2)(reg, value)
    msgs = (I2CMsg * 1)()
    msgs[0].addr = ADDR
    msgs[0].flags = 0
    msgs[0].len = 2
    msgs[0].buf = wbuf
    xfer(fd, msgs)
    time.sleep(SETTLE)
    got = read_reg(fd, reg)[0]
    if got != value:
        raise SystemExit(f"verify reg 0x{reg:02x}")
    return got


def write_bytes(fd, payload):
    buf = (ctypes.c_uint8 * len(payload))(*payload)
    msgs = (I2CMsg * 1)()
    msgs[0].addr = ADDR
    msgs[0].flags = 0
    msgs[0].len = len(payload)
    msgs[0].buf = buf
    xfer(fd, msgs)


def read_bytes(fd, n):
    buf = (ctypes.c_uint8 * n)()
    msgs = (I2CMsg * 1)()
    msgs[0].addr = ADDR
    msgs[0].flags = I2C_M_RD
    msgs[0].len = n
    msgs[0].buf = buf
    xfer(fd, msgs)
    return bytes(buf)


def crc8(data):
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc >> 1) ^ 0x8C) if (crc & 1) else (crc >> 1)
    return crc & 0xFF


def module_file(kind):
    digest, paths = MODULES[kind]
    for name in paths:
        path = Path(name)
        if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
            return path
    raise SystemExit("缺少匹配的 " + kind + " 模块")


def insmod(kind, loaded):
    if loaded:
        return
    path = module_file(kind)
    rc = os.spawnvp(os.P_WAIT, "insmod", ["insmod", str(path)])
    if rc:
        raise SystemExit("加载 " + kind + " 失败")


def apply_route(fd):
    status = read_reg(fd, 0x0C)[0]
    if not (status & 0x80):
        raise SystemExit("no plug")
    orientation = 2 if (status & 0x40) else 1
    want = (0xA1, 0x30) if orientation == 1 else (0x1A, 0x03)
    dx = read_reg(fd, 0x01)[0]
    acc = read_reg(fd, 0x02)[0]
    if (dx, acc) == want:
        return orientation
    steps = ((0x01, 0x81), (0x01, 0xA1), (0x02, 0x30)) if orientation == 1 else (
        (0x01, 0x18), (0x01, 0x1A), (0x02, 0x03)
    )
    for reg, value in steps:
        write_reg(fd, reg, value)
    return orientation


def transfer(fd, tx, rx_len, rx_type, digital_id=False):
    tx_len = len(tx)
    win = bytes(reversed(tx)) + bytes(((rx_len - 1) << 1,))
    base = 0x60 - tx_len
    go = ((tx_len - 1) << 1) | 1
    write_bytes(fd, (0x60, 0x01))
    write_bytes(fd, bytes((base,)) + win)
    write_bytes(fd, (0x61, go))
    for step in range(11):
        ev = read_reg(fd, 0x0D)[0]
        if ev & 0x80:
            write_reg(fd, 0x0A, read_reg(fd, 0x0A)[0])
        if (digital_id and (ev & 0x08)) or ((ev & 0x38) == 0x10):
            break
        if ev & 0x20:
            raise RuntimeError("idbus error")
        if ev & 0x04:
            raise RuntimeError("idbus reset")
        if (ev & 0x40) or step == 10:
            raise TimeoutError("idbus timeout")
        time.sleep(0.01)
    else:
        raise TimeoutError("idbus timeout")
    frame = read_reg(fd, 0x20, rx_len + 1)
    if digital_id:
        read_reg(fd, 0x0C)
    if rx_type and frame[0] != rx_type:
        raise RuntimeError("bad opcode")
    if crc8(frame[:rx_len]) != frame[rx_len]:
        raise RuntimeError("bad crc")
    return frame


def identify_and_handshake(fd):
    rev = read_reg(fd, 0x0F)[0]
    if rev not in (0x89, 0x8A):
        raise SystemExit("tristar revision")
    frame = transfer(fd, (0x74, 0x00, 0x02), 7, 0x75, digital_id=True)
    kind = {b"\x11\xf0": "camera-usb2", b"\x18\xfe": "camera-usb3"}.get(frame[1:3], "unknown")
    if kind == "unknown":
        raise SystemExit("accessory kind")
    state = transfer(fd, (0x72,), 5, 0x73)
    flags = (state[1] & ~0x08) | 0x40
    transfer(fd, (0x70, flags, state[2]), 1, 0x71)
    return kind


def usb_summary():
    devices = Path("/sys/bus/usb/devices")
    ids = []
    hid = 0
    for item in devices.glob("*"):
        if ":" in item.name or not (item / "idVendor").is_file():
            continue
        vendor = val(item / "idVendor")
        product = val(item / "idProduct")
        if vendor in ("1d6b", "unavailable"):
            continue
        ids.append(vendor + ":" + product)
    for item in devices.glob("*:*/bInterfaceClass"):
        if val(item) == "03" and (item.parent / "driver").is_symlink():
            hid += 1
    return sorted(ids), hid


def observe():
    ids, hid = usb_summary()
    print(
        "client={client} nodes={nodes} acc={acc} devices={devices} hid={hid}".format(
            client=val(client_path()),
            nodes=val(NODES),
            acc=val(ACC).split()[0] + " " + (val(ACC).split()[1] if ACC.is_file() else "bm3=unknown"),
            devices=",".join(ids) or "none",
            hid=hid,
        )
    )
    return ids, hid


def main():
    if b"apple,j210" not in Path("/proc/device-tree/compatible").read_bytes().split(b"\0"):
        raise SystemExit("J210 required")
    if val(USBDEV) != "disabled":
        raise SystemExit("当前不是延迟主机树")
    path = client_path()
    if val(NODES).startswith("published=1") and val(path) == "4":
        observe()
        print("USB Host 已在运行。")
        return 0
    insmod("i2c3", I2C3.is_file())
    bus = find_bus()
    ensure_i2c_dev(bus)
    fd = os.open("/dev/i2c-" + bus, os.O_RDWR)
    try:
        status = read_reg(fd, 0x0C)[0]
        if not (status & 0x80):
            print("USB Host 等待转接头。桌面可继续用。")
            return 0
        apply_route(fd)
        insmod("acc", ACC.is_file())
        if "on=1" not in val(ACC).split():
            write_sysfs(ACC, "on")
        if "bm3=1" not in val(ACC).split():
            write_sysfs(ACC, "bm3")
        identify_and_handshake(fd)
    finally:
        os.close(fd)
    current = val(path)
    if current not in ("1", "4"):
        raise SystemExit("client 值异常，未改写")
    if current != "4":
        write_sysfs(path, "4")
        if val(path) != "4":
            raise SystemExit("client 回读失败")
    insmod("nodes", NODES.is_file())
    deadline = time.monotonic() + 8
    ids, hid = [], 0
    while time.monotonic() < deadline:
        ids, hid = usb_summary()
        if ids:
            break
        time.sleep(1)
    if not val(NODES).startswith("published=1"):
        raise SystemExit("主机节点未发布")
    observe()
    print("USB Host 已发布。下游", len(ids), "HID", hid)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
