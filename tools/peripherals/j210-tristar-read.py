"""Read J210 Tristar registers. No mux writes, no SMC writes."""
from pathlib import Path
import ctypes
import fcntl
import os
import sys

I2C_RDWR = 0x0707
I2C_M_RD = 0x0001
ADDR = 0x1A
# Read-only selectors. Skip 0x0a/0x0d; CBTL1610 notes say they may have side effects.
REGS = (0x01, 0x02, 0x0C, 0x0F)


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
    roots = [Path("/sys/bus/i2c/devices"), Path("/sys/class/i2c-dev"), Path("/sys/class/i2c-adapter")]
    for root in roots:
        if not root.exists():
            continue
        for adapter in sorted(root.glob("i2c-*")):
            of_node = adapter / "of_node"
            name_path = adapter / "name"
            name = name_path.read_text().strip() if name_path.exists() else ""
            target = os.path.realpath(of_node) if of_node.exists() else ""
            device = os.path.realpath(adapter / "device") if (adapter / "device").exists() else ""
            if "23501c000" in target or "23501c000" in name or "23501c000" in device:
                return adapter.name.split("-", 1)[1], name or device
    raise SystemExit("i2c3 adapter not found")


def read_reg(fd, reg):
    wbuf = (ctypes.c_uint8 * 1)(reg)
    rbuf = (ctypes.c_uint8 * 1)()
    msgs = (I2CMsg * 2)()
    msgs[0].addr = ADDR
    msgs[0].flags = 0
    msgs[0].len = 1
    msgs[0].buf = wbuf
    msgs[1].addr = ADDR
    msgs[1].flags = I2C_M_RD
    msgs[1].len = 1
    msgs[1].buf = rbuf
    data = I2CRdwr(msgs, 2)
    fcntl.ioctl(fd, I2C_RDWR, data)
    return rbuf[0]


def main():
    if b"apple,j210" not in Path("/proc/device-tree/compatible").read_bytes().split(b"\0"):
        raise SystemExit("J210 required")
    bus, name = find_bus()
    path = f"/dev/i2c-{bus}"
    fd = os.open(path, os.O_RDWR)
    print(f"adapter i2c-{bus} name={name} addr=0x{ADDR:02x}")
    try:
        for reg in REGS:
            try:
                val = read_reg(fd, reg)
                print(f"reg 0x{reg:02x}=0x{val:02x}")
            except OSError as exc:
                print(f"reg 0x{reg:02x} error={exc.errno}")
                return 1
    finally:
        os.close(fd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
