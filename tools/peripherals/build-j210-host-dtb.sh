#!/bin/sh
# Offline J210 DTB build.
# Formal/baseline DTB is unchanged. Disabled candidate stays non-bootable.
# Test DTB enables EHCI/OHCI and disables usbdev. Do not install or boot it here.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"

GIT=build/v031/offline.git
PIN=6f022a996b9d5a4696cd5aa183085788641af508
test "$(git --git-dir="$GIT" rev-parse pinned)" = "$PIN"
test "$(dtc -v)" = "Version: DTC 1.7.2"

work=build/274
rm -rf "$work"
mkdir -p "$work/src" "$work/base" "$work/cand" "$work/test"
git --git-dir="$GIT" archive pinned \
	arch/arm64/boot/dts/apple \
	include/dt-bindings \
	include/uapi/linux/input-event-codes.h \
	arch/arm64/configs/orchard_apple16k_defconfig \
	| tar -x -C "$work/src"
test -f "$work/src/include/dt-bindings/input/linux-event-codes.h"

compile_dtb() {
	srcroot=$1
	out=$2
	clang -E -P -x assembler-with-cpp -nostdinc -undef -D__DTS__ \
		-I "$srcroot/include" \
		"$srcroot/arch/arm64/boot/dts/apple/t8020-j210.dts" \
		-o "$out.dts"
	dtc -@ -I dts -O dtb -o "$out" "$out.dts"
}

compile_dtb "$work/src" "$work/base/t8020-j210.dtb"
compile_dtb "$work/src" "$work/base/t8020-j210-rebuild.dtb"
cmp "$work/base/t8020-j210.dtb" "$work/base/t8020-j210-rebuild.dtb"

cp -R "$work/src" "$work/src-patched"
patch -d "$work/src-patched" -p1 < tools/peripherals/patches/j210-usb-host-nodes.patch
tail -1 "$work/src-patched/arch/arm64/boot/dts/apple/t8020-j210.dts" | grep -qx '};'
compile_dtb "$work/src-patched" "$work/cand/t8020-j210.dtb"
compile_dtb "$work/src-patched" "$work/cand/t8020-j210-rebuild.dtb"
cmp "$work/cand/t8020-j210.dtb" "$work/cand/t8020-j210-rebuild.dtb"

cp -R "$work/src" "$work/src-test"
patch -d "$work/src-test" -p1 < tools/peripherals/patches/j210-usb-host-test.patch
tail -1 "$work/src-test/arch/arm64/boot/dts/apple/t8020-j210.dts" | grep -qx '};'
compile_dtb "$work/src-test" "$work/test/t8020-j210.dtb"
compile_dtb "$work/src-test" "$work/test/t8020-j210-rebuild.dtb"
cmp "$work/test/t8020-j210.dtb" "$work/test/t8020-j210-rebuild.dtb"

/usr/bin/python3 -B - "$work" <<'PY'
from pathlib import Path
import subprocess, sys, hashlib

work = Path(sys.argv[1])
base = work / "base/t8020-j210.dtb"
cand = work / "cand/t8020-j210.dtb"
test = work / "test/t8020-j210.dtb"

def fdtget(*args):
    return subprocess.check_output(["fdtget", *args], text=True).strip()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def cells(dtb, node, prop):
    raw = fdtget("-t", "u", str(dtb), node, prop)
    return " ".join(str(int(x, 0)) for x in raw.split())

def missing(dtb, node, prop):
    return subprocess.run(
        ["fdtget", str(dtb), node, prop],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode != 0

base_children = fdtget("-l", str(base), "/soc/bus@239000000")
assert "ehci@239200000" not in base_children
assert "ohci@239300000" not in base_children
usbdev = fdtget("-t", "s", str(base), "/__symbols__", "usbdev")
assert fdtget("-t", "s", str(base), usbdev, "dr_mode") == "peripheral"
assert missing(base, usbdev, "status")

root = "/soc/bus@239000000"
assert fdtget(str(base), root, "ranges") == ""
assert missing(base, root, "dma-ranges")
assert missing(base, "/soc", "dma-ranges")

def check_hosts(dtb, status, usbdev_disabled):
    phy = fdtget("-t", "s", str(dtb), "/__symbols__", "ausbphy0")
    dart = fdtget("-t", "s", str(dtb), "/__symbols__", "dart_usb")
    hostpd = fdtget("-t", "s", str(dtb), "/__symbols__", "ps_usb2host0")
    usbdev_path = fdtget("-t", "s", str(dtb), "/__symbols__", "usbdev")
    ehci_sym = fdtget("-t", "s", str(dtb), "/__symbols__", "usb_ehci")
    ohci_sym = fdtget("-t", "s", str(dtb), "/__symbols__", "usb_ohci")
    assert ehci_sym.endswith("ehci@239200000"), ehci_sym
    assert ohci_sym.endswith("ohci@239300000"), ohci_sym
    phy_h = fdtget(str(dtb), phy, "phandle")
    dart_h = fdtget(str(dtb), dart, "phandle")
    pd_h = fdtget(str(dtb), hostpd, "phandle")
    if usbdev_disabled:
        assert fdtget("-t", "s", str(dtb), usbdev_path, "status") == "disabled"
    else:
        assert fdtget("-t", "s", str(dtb), usbdev_path, "dr_mode") == "peripheral"
        assert missing(dtb, usbdev_path, "status")
    assert fdtget("-t", "s", str(dtb), "/soc/i2c@23501c000", "status") == "disabled"
    assert "tristar" not in fdtget("-l", str(dtb), "/soc/i2c@23501c000")
    expect = {
        "ehci@239200000": {
            "compatible": "apple,t8020-ehci generic-ehci",
            "reg": "2 958398464 0 65536",
            "interrupts": "0 446 4",
            "iommus": f"{int(dart_h, 0)} 1",
        },
        "ohci@239300000": {
            "compatible": "apple,t8020-ohci generic-ohci",
            "reg": "2 959447040 0 65536",
            "interrupts": "0 447 4",
            "iommus": f"{int(dart_h, 0)} 2",
        },
    }
    for name, props in expect.items():
        node = f"{root}/{name}"
        assert fdtget("-t", "s", str(dtb), node, "compatible") == props["compatible"]
        assert fdtget("-t", "s", str(dtb), node, "status") == status
        assert fdtget("-t", "s", str(dtb), node, "phy-names") == "usb2-phy"
        assert cells(dtb, node, "reg") == props["reg"]
        assert cells(dtb, node, "interrupts") == props["interrupts"]
        assert cells(dtb, node, "phys") == f"{int(phy_h, 0)} 3"
        assert cells(dtb, node, "iommus") == props["iommus"]
        assert cells(dtb, node, "power-domains") == str(int(pd_h, 0))
        assert missing(dtb, node, "clocks")

check_hosts(cand, "disabled", False)
check_hosts(test, "okay", True)

cfg = (work / "src/arch/arm64/configs/orchard_apple16k_defconfig").read_text()
for key in (
    "CONFIG_USB_EHCI_HCD=y",
    "CONFIG_USB_EHCI_HCD_PLATFORM=y",
    "CONFIG_USB_OHCI_HCD=y",
    "CONFIG_USB_OHCI_HCD_PLATFORM=y",
    "CONFIG_PHY_APPLE_AUSB=y",
):
    assert key in cfg.splitlines(), key

print("baseline_sha256", sha(base))
print("disabled_sha256", sha(cand))
print("test_sha256", sha(test))
print("baseline_bytes", base.stat().st_size)
print("disabled_bytes", cand.stat().st_size)
print("test_bytes", test.stat().st_size)
print("PASS formal baseline unchanged; disabled candidate and separate test DTB compiled. Test DTB is not a boot artifact.")
PY
