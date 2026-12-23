"""J210 camera-adapter ID-bus exchange. Prints no serials. No SMC writes."""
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
TX_END = 0x60
GO = 0x61
RX = 0x20
EVENT = 0x0D
STATUS = 0x0C
CTRL = 0x05
FAULT = 0x0A
REV = 0x0F
PREPARE = 0x01
EV_DONE = 0x10
EV_DONE_MASK = 0x38
EV_ERROR = 0x20
EV_RESET = 0x04
EV_TIMEOUT = 0x40
EV_FAULT = 0x80
EV_DIGITAL_ID = 0x08
CTRL_BREAK = 0x04
CTRL_RESET = 0x08


class I2CMsg(ctypes.Structure):
    _fields_ = [
        ("addr", ctypes.c_uint16),
        ("flags", ctypes.c_uint16),
        ("len", ctypes.c_uint16),
        ("buf", ctypes.POINTER(ctypes.c_uint8)),
    ]


class I2CRdwr(ctypes.Structure):
    _fields_ = [("msgs", ctypes.POINTER(I2CMsg)), ("nmsgs", ctypes.c_uint32)]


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
    fcntl.ioctl(fd, I2C_RDWR, I2CRdwr(msgs, len(msgs)))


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


def write_reg(fd, reg, val):
    write_bytes(fd, (reg, val))


def read_reg(fd, reg, n=1):
    write_bytes(fd, (reg,))
    return read_bytes(fd, n)


def crc8(data):
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc >> 1) ^ 0x8C) if (crc & 1) else (crc >> 1)
    return crc & 0xFF


def observe_usb():
    ports = []
    for path in (
        "/sys/bus/usb/devices/1-0:1.0/usb1-port1/state",
        "/sys/bus/usb/devices/2-0:1.0/usb2-port1/state",
    ):
        ports.append(Path(path).read_text().strip() if Path(path).exists() else "missing")
    devices = sorted(p.name for p in Path("/sys/bus/usb/devices").glob("*") if ":" not in p.name)
    return ports, devices


class Idbus:
    def __init__(self, fd):
        self.fd = fd
        self.break_pending = False

    def ack_fault(self):
        val = read_reg(self.fd, FAULT)[0]
        write_reg(self.fd, FAULT, val)

    def send_break(self):
        ctrl = read_reg(self.fd, CTRL)[0]
        write_reg(self.fd, CTRL, ctrl | CTRL_BREAK)
        read_reg(self.fd, CTRL)

    def abort(self):
        write_reg(self.fd, TX_END, PREPARE)
        self.break_pending = True

    def transfer(self, tx, rx_len, rx_type, digital_id=False, check=True):
        tx_len = len(tx)
        win = bytes(reversed(tx)) + bytes(((rx_len - 1) << 1,))
        base = TX_END - tx_len
        go = ((tx_len - 1) << 1) | 1
        if self.break_pending:
            self.break_pending = False
            self.send_break()
        write_reg(self.fd, TX_END, PREPARE)
        write_bytes(self.fd, bytes((base,)) + win)
        back = read_reg(self.fd, base, len(win))
        if back != win:
            raise RuntimeError("tx window mismatch")
        write_reg(self.fd, GO, go)
        for step in range(11):
            ev = read_reg(self.fd, EVENT)[0]
            if ev & EV_FAULT:
                self.ack_fault()
            if (digital_id and (ev & EV_DIGITAL_ID)) or ((ev & EV_DONE_MASK) == EV_DONE):
                break
            if ev & EV_ERROR:
                raise RuntimeError("idbus error")
            if ev & EV_RESET:
                raise RuntimeError("idbus reset")
            if (ev & EV_TIMEOUT) or step == 10:
                raise TimeoutError("idbus timeout")
            time.sleep(0.01)
        else:
            raise TimeoutError("idbus timeout")
        frame = read_reg(self.fd, RX, rx_len + 1)
        if digital_id:
            read_reg(self.fd, STATUS)
        if check:
            if rx_type and frame[0] != rx_type:
                raise RuntimeError(f"bad opcode 0x{frame[0]:02x}")
            if crc8(frame[:rx_len]) != frame[rx_len]:
                raise RuntimeError("bad crc")
        return frame

    def identify(self):
        rev = read_reg(self.fd, REV)[0]
        if rev not in (0x89, 0x8A):
            raise RuntimeError(f"revision 0x{rev:02x}")
        for reg in (STATUS, EVENT, CTRL, 0x01, 0x02, 0x17, FAULT):
            read_reg(self.fd, reg)
        read_reg(self.fd, RX, 8)
        ev = read_reg(self.fd, EVENT)[0]
        ctrl = read_reg(self.fd, CTRL)[0]
        if ev & EV_FAULT:
            self.ack_fault()
        if ctrl & CTRL_RESET:
            write_reg(self.fd, CTRL, ctrl & ~CTRL_RESET)
            time.sleep(0.02)
            if read_reg(self.fd, CTRL)[0] & CTRL_RESET:
                raise RuntimeError("idbus held in reset")
        frame = self.transfer((0x74, 0x00, 0x02), 7, 0x75, digital_id=True)
        return frame[1:3]

    def accessory_info(self, model, osversion):
        reads = ((0x76, 11, 0x77), (0x78, 21, 0x79), (0x7A, 21, 0x7B))
        self.break_pending = False
        results = []
        for cmd, rx_len, rx_type in reads:
            frame = self.transfer((cmd,), rx_len, rx_type)
            results.append((cmd, True, frame[0]))
        for kind, text in ((0, model), (1, osversion)):
            data = text.encode("ascii")[:32]
            tx = bytes((0x84, kind, 0, len(data))) + data
            try:
                self.transfer(tx, 1, 0, check=False)
                results.append((0x84, True, kind))
            except TimeoutError:
                self.abort()
                results.append((0x84, False, kind))
        return results

    def handshake(self, acc_on=True, need_vbus=False):
        status = read_reg(self.fd, STATUS)[0]
        if need_vbus and (status & 0x03) != 0x03:
            raise RuntimeError("no vbus")
        ctrl = read_reg(self.fd, CTRL)[0]
        if ctrl & CTRL_RESET:
            raise RuntimeError("idbus held in reset")
        state = self.transfer((0x72,), 5, 0x73)
        flags = state[1] & ~0x08
        if acc_on:
            flags = (flags & ~0x40) | 0x40
        else:
            flags &= ~0x40
        self.transfer((0x70, flags, state[2]), 1, 0x71)
        return status


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("info", "handshake", "identify"))
    args = parser.parse_args()
    if b"apple,j210" not in Path("/proc/device-tree/compatible").read_bytes().split(b"\0"):
        raise SystemExit("J210 required")
    bus = find_bus()
    fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    try:
        ib = Idbus(fd)
        if args.action == "identify":
            prefix = ib.identify()
            print(f"identify class={prefix[0]} {prefix[1]}")
        elif args.action == "info":
            prefix = ib.identify()
            print(f"identify class={prefix[0]} {prefix[1]}")
            results = ib.accessory_info("iPad11,1", "Deb13")
            for cmd, ok, extra in results:
                print(f"info cmd=0x{cmd:02x} ok={ok} extra={extra}")
        else:
            status = ib.handshake(acc_on=True, need_vbus=False)
            print(f"handshake status=0x{status:02x}")
        print(
            "route dx=0x{:02x} acc=0x{:02x} status=0x{:02x}".format(
                read_reg(fd, 0x01)[0], read_reg(fd, 0x02)[0], read_reg(fd, 0x0C)[0]
            )
        )
        ports, devices = observe_usb()
        print("ports", ports)
        print("usb_devices", devices)
    finally:
        os.close(fd)


if __name__ == "__main__":
    sys.exit(main() or 0)
