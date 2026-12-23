"""Apply or restore J210 camera-adapter Tristar routes. No SMC writes."""
from pathlib import Path
import argparse
import ctypes
import fcntl
import os
import sys
import time

I2C_RDWR = 0x0707
I2C_M_RD = 0x0001
ADDR = 0x1A
SETTLE = 0.005


class I2CMsg(ctypes.Structure):
    _fields_ = [
        ("addr", ctypes.c_uint16),
        ("flags", ctypes.c_uint16),
        ("len", ctypes.c_uint16),
        ("buf", ctypes.POINTER(ctypes.c_uint8)),
    ]


class I2CRdwr(ctypes.Structure):
    _fields_ = [
        ("msgs", ctypes.POINTER(I2CMsg)),
        ("nmsgs", ctypes.c_uint32),
    ]


def find_bus():
    root = Path("/sys/bus/i2c/devices")
    for adapter in sorted(root.glob("i2c-*")):
        of_node = adapter / "of_node"
        name = (adapter / "name").read_text().strip() if (adapter / "name").exists() else ""
        target = os.path.realpath(of_node) if of_node.exists() else ""
        if "23501c000" in target or "23501c000" in name:
            return adapter.name.split("-", 1)[1]
    raise SystemExit("i2c3 adapter not found")


def xfer(fd, msgs):
    data = I2CRdwr(msgs, len(msgs))
    fcntl.ioctl(fd, I2C_RDWR, data)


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


def write_reg(fd, reg, val):
    wbuf = (ctypes.c_uint8 * 2)(reg, val)
    msgs = (I2CMsg * 1)()
    msgs[0].addr = ADDR
    msgs[0].flags = 0
    msgs[0].len = 2
    msgs[0].buf = wbuf
    xfer(fd, msgs)
    time.sleep(SETTLE)
    got = read_reg(fd, reg)[0]
    if got != val:
        raise SystemExit(f"verify reg 0x{reg:02x}: wrote 0x{val:02x} read 0x{got:02x}")
    return got


def crc8(data):
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc >> 1) ^ 0x8C) if (crc & 1) else (crc >> 1)
    return crc & 0xFF


def classify_id(fd):
    before = read_reg(fd, 0x0C)[0]
    packet = read_reg(fd, 0x20, 8)
    after = read_reg(fd, 0x0C)[0]
    ok = before == after and (before & 0x84) == 0x80 and packet[0] == 0x75 and crc8(packet[:7]) == packet[7]
    prefix = packet[1:3] if ok else b""
    kind = {b"\x11\xf0": "camera-usb2", b"\x18\xfe": "camera-usb3"}.get(prefix, "unknown")
    return {
        "status_before": before,
        "status_after": after,
        "crc_ok": ok,
        "kind": kind if ok else "unstable-or-absent",
        "class0": prefix[0] if prefix else None,
        "class1": prefix[1] if prefix else None,
    }


def observe_usb():
    ports = []
    for path in (
        "/sys/bus/usb/devices/1-0:1.0/usb1-port1/state",
        "/sys/bus/usb/devices/2-0:1.0/usb2-port1/state",
    ):
        ports.append(Path(path).read_text().strip() if Path(path).exists() else "missing")
    devices = sorted(p.name for p in Path("/sys/bus/usb/devices").glob("*") if ":" not in p.name)
    return ports, devices


def apply_route(fd):
    status = read_reg(fd, 0x0C)[0]
    dx = read_reg(fd, 0x01)[0]
    acc = read_reg(fd, 0x02)[0]
    rev = read_reg(fd, 0x0F)[0]
    print(f"before rev=0x{rev:02x} status=0x{status:02x} dx=0x{dx:02x} acc=0x{acc:02x}")
    if not (status & 0x80):
        raise SystemExit("no plug")
    orientation = 2 if (status & 0x40) else 1
    if orientation == 1:
        steps = (("dx", 0x01, 0x81), ("dx", 0x01, 0xA1), ("acc", 0x02, 0x30))
    else:
        steps = (("dx", 0x01, 0x18), ("dx", 0x01, 0x1A), ("acc", 0x02, 0x03))
    print(f"orientation={orientation}")
    for name, reg, val in steps:
        write_reg(fd, reg, val)
        print(f"wrote {name} 0x{reg:02x}=0x{val:02x}")
    print(
        f"after dx=0x{read_reg(fd, 0x01)[0]:02x} acc=0x{read_reg(fd, 0x02)[0]:02x} "
        f"status=0x{read_reg(fd, 0x0C)[0]:02x}"
    )


def restore_route(fd):
    write_reg(fd, 0x02, 0x00)
    write_reg(fd, 0x01, 0x00)
    print(
        f"restored dx=0x{read_reg(fd, 0x01)[0]:02x} acc=0x{read_reg(fd, 0x02)[0]:02x}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("id", "apply", "restore", "status"))
    args = parser.parse_args()
    if b"apple,j210" not in Path("/proc/device-tree/compatible").read_bytes().split(b"\0"):
        raise SystemExit("J210 required")
    bus = find_bus()
    fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    try:
        if args.action == "id":
            info = classify_id(fd)
            print(
                "id crc_ok={crc_ok} kind={kind} class={class0} {class1} "
                "status=0x{status_before:02x}/0x{status_after:02x}".format(**info)
            )
        elif args.action == "apply":
            apply_route(fd)
        elif args.action == "restore":
            restore_route(fd)
        else:
            print(
                f"rev=0x{read_reg(fd, 0x0F)[0]:02x} status=0x{read_reg(fd, 0x0C)[0]:02x} "
                f"dx=0x{read_reg(fd, 0x01)[0]:02x} acc=0x{read_reg(fd, 0x02)[0]:02x}"
            )
        ports, devices = observe_usb()
        print("ports", ports)
        print("usb_devices", devices)
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main() or 0)
