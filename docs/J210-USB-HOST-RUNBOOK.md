# J210 USB Host 移植操作手册

2026-12-23 · [移植计划](J210-USB-HOST-PLAN.md) · [本轮结果](results/J210-USB-HOST-270.md) · [测试报告模板](TEST-REPORT.md)

仅用于 J210AP。第 1 节可在项目根目录运行。第 2–4 节是开发工作，需独立 Linux 构建环境。第 5 节只读。第 6–8 节是候选驱动完成后的现场流程。当前仓库没有可直接启动的新版 Host 镜像或已验证的新角色写入命令。

## 1. Mac 上复核基线

需要 Git、Node.js 20+ 和 Python 3。使用系统 Python，避免本机 PATH 指向无输出的解释器。逐条执行，失败时先定位原因。

```sh
git status --short --branch
git log -3 --oneline
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/peripherals/test_host_audit.py
/usr/bin/python3 -B tools/peripherals/test_host_observe.py
/usr/bin/python3 -B tools/full/test_desktop.py
sh tools/launch/test.sh
grep -nE 'dwc2_is_bound|of_changeset_apply|phy_sig_host|destroy_hosts|leave_host' tools/peripherals/j210-usb-host.c
```

核对进入 host 前的 DWC2 检查、可能发布设备的 apply、绑定后才执行的 phy_sig_host，以及退出时的清理。现有 leave_host 不负责重绑 DWC2，旧脚本单独完成重绑。

以下两项额外检查依赖本机 Orchard ADT 缓存、固定 DTB 及 dtc 工具。缺少时记录未测，基础检查仍可独立完成。

```sh
/usr/bin/python3 -B tools/peripherals/j210-host-audit.py
sh tools/peripherals/build-host-draft.sh
LC_ALL=C shasum -a 256 build/full/j210-usb-host-disabled.dtb
```

预期 i2c3、CBTL1612、D2652、SMC rLD6，ready_for_host_boot 为 false。合并后 EHCI/OHCI 都为 disabled，DWC2 仍是 peripheral。此 DTB 仅供差异检查，不安装、不引导。

## 2. 在仓库外固定两份内核源码

首次取源码需要联网和足够磁盘。在独立 Linux 开发机执行。下面在新建目录操作，避免覆盖现有内核目录。使用 GitHub PR 引用获取后核对完整 SHA。若 PR 已更新，优先取固定提交，哈希不符则停下复核。

```sh
set -eu
LAB=$(mktemp -d "$HOME/j210-host.XXXXXXXX")
echo "$LAB"
BASE=6f022a996b9d5a4696cd5aa183085788641af508
REF=230f02a342403a305356307cb0b7aac0766825d5
git init -q "$LAB/linux"
cd "$LAB/linux"
git remote add origin https://github.com/OrchardLinux/linux.git
git remote add xs https://github.com/smbdsbrain/linux.git
git fetch --no-tags --depth=1 origin "$BASE"
git switch --detach "$BASE"
git fetch --no-tags --depth=1 xs "$REF" || git fetch --no-tags --depth=1 origin refs/pull/559/head
test "$(git rev-parse FETCH_HEAD)" = "$REF"
git branch xs-reference "$REF"
git rev-parse HEAD xs-reference
git show xs-reference:drivers/usb/roles/apple-t8020-usb-role.c | sed -n '126,243p'
git show xs-reference:drivers/bus/apple-usbcomplex.c | sed -n '354,415p'
git diff "$BASE" "$REF" -- drivers/phy/apple/ausb.c
git grep -nE 'apple_usbcomplex_set_host|USB_ROLES_APPLE_T8020|t8020.*reset' xs-reference -- drivers
git grep -nE 'apple_usbcomplex_set_host|USB_ROLES_APPLE_T8020' HEAD -- drivers || true
```

BASE 为项目历史基线，REF 为 [Linux #559](https://github.com/OrchardLinux/linux/pull/559) 本轮锁定的集成代码。两端差异可能包含其他上游演进，不能整段套用。角色驱动 GPL-2.0-only，其他文件按各自 SPDX 核对。上游代码只在独立内核树中维护。核实实际 J210 的源树、补丁集、配置、模块符号、DTB 和启动器清单。历史锁与当前不一致时，以下构建只用于演练，另从实际基线建立实验分支。

## 3. 分开构建基线与候选

在同一 Linux shell 中操作。准备 arm64 可用的 LLVM/Clang、LLD、GNU make、bc、flex、bison、OpenSSL 与 ELF 开发包，按配置补齐 pahole 等依赖。留存版本。下例使用 Orchard 16 KB 默认配置，若实际设备使用定制配置，两个构建必须同步改用同一份已核对配置。不要在 J210 上原地替换内核。

```sh
cd "$LAB/linux"
clang --version
make --version
git ls-files --error-unmatch arch/arm64/configs/orchard_apple16k_defconfig arch/arm64/boot/dts/apple/t8020-j210.dts
build_j210_host_tree() {
    out="$LAB/$1"
    mkdir -p "$out"
    make ARCH=arm64 LLVM=1 O="$out" orchard_apple16k_defconfig
    grep -qx CONFIG_ARM64_16K_PAGES=y "$out/.config"
    make ARCH=arm64 LLVM=1 O="$out" -j4 Image modules apple/t8020-j210.dtb
    git rev-parse HEAD > "$out/source-revision"
    (cd "$out" && sha256sum .config arch/arm64/boot/Image arch/arm64/boot/dts/apple/t8020-j210.dtb > SHA256SUMS)
}
build_j210_host_tree baseline
git switch -c j210-host-port
```

先按第 4 节实现并提交内核改动，再执行下列检查。不要只复制 .ko。核对 vermagic、Module.symvers、签名要求和系统所需模块，避免把构建通过当成可以加载。

```sh
cd "$LAB/linux"
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" != "$BASE"
git diff --check "$BASE" HEAD
git diff --stat "$BASE" HEAD
build_j210_host_tree candidate
scripts/diffconfig "$LAB/baseline/.config" "$LAB/candidate/.config"
grep -E '^CONFIG_(ARM64_16K_PAGES|USB_ROLES_APPLE_T8020|USB_ROLE_SWITCH|USB_EHCI_HCD_PLATFORM|USB_OHCI_HCD_PLATFORM|USB_DWC2|PHY_APPLE_AUSB|USB_HID|HID_GENERIC|INPUT_EVDEV)=' "$LAB/candidate/.config"
for tree in baseline candidate; do
    dtc -q -I dtb -O dts -s "$LAB/$tree/arch/arm64/boot/dts/apple/t8020-j210.dtb" > "$LAB/$tree.dts"
done
diff -u "$LAB/baseline.dts" "$LAB/candidate.dts" || test "$?" = 1
```

确认目标配置逐项存在，若符号更名须追到对应 Kconfig。检查 DTB 中的实际 phandle 目标、IRQ 446/447、DART 1/2、共享 PHY 和 ps_usb2host0。默认只允许设备端工作。确认内屏、无线、触摸和扬声器保护未变。若角色驱动内建，避免同时部署旧运行期模块。

## 4. 修改顺序与故障测试

在驱动内完成以下动作，禁止通过 /dev/mem 现场裸写。严禁 USB_CTL=3。不要在 EHCI 运行后追加寄存器轮询，XS 有 SError 记录。

1. 建立唯一角色锁和资源标志。以 device 启动，拒绝重复拥有端口。确认附件稳定、方向、外部供电、电池健康、温度及 Wi-Fi 恢复条件。未知状态拒绝开启。由 J210 专用接口管理 i2c3 和 rLD6。
2. 记录原 gadget 绑定，确认无在用传输。按已验证方向准备路由，释放 gadget 与 DWC2，检查实际驱动已解绑。完成附件开启与 Power ACK，再复核方向、在线状态和异常。插拔可能清除路由。
3. 获取 PHY 引用并进入 host。在同一临界区再次确认 DWC2、EHCI、OHCI 都未绑定。检查原 client 为设备态，保存原值和 EHCI INCR 字段。先登记待回滚状态，再尝试选择。
4. 对照 [complex 代码](https://github.com/smbdsbrain/linux/blob/230f02a342403a305356307cb0b7aac0766825d5/drivers/bus/apple-usbcomplex.c#L369-L413)，只更新低三位，验证回读。依次做第二次 PHY 复位、抖动修正、掩码设置 EHCI INCR。保留其他位和 remap。任何错误都走统一退出。
5. 完成以上步骤后才发布主机节点。动态路径的边界在 of_changeset_apply 之前。静态路径先确保节点不会自动探测。给绑定设置超时，处理仅一个控制器成功的情况。在有效的初始化窗口只采样一次连接状态。
6. 拔出、超时或异常时禁止新请求，停止会话工作，移除已启动主控并确认解除绑定。按板级流程停止附件，恢复 client、INCR、PHY device 和路由。恢复成功后重绑 DWC2，再恢复原 gadget。回读失败时严禁双控制器抢占，保留 Wi-Fi 和错误状态。

| 离线注入点 | 预期断言 |
|---|---|
| 已在切换、附件不明、Wi-Fi 不通 | 不拆 gadget，不写电源 |
| DWC2 仍绑定、方向变化、ACK 失败 | 不发布 HCD，撤销已取得资源 |
| client 写后回读失败、第二次复位失败 | 即使选择函数报错也恢复已改字段 |
| EHCI 成功、OHCI 超时 | 删除已启动主控，核对无残留节点和引用 |
| 拔出与定时器同时发生 | 清理一次，无死锁、重复释放或重复绑定 |
| 恢复 client 失败 | 停止重绑，保留远程诊断，报告未恢复 |

这些是待实现的测试，现有 Python 单测未覆盖内核故障注入。

## 5. 首次接机只读

Mac 已具备本机 SSH 配对资料时执行。不要用桌面启动入口代替只读命令。

```sh
/usr/bin/python3 -B tools/full/desktop.py host-status
```

已登录 J210 的 Linux shell 内执行以下只读检查。原始输出留在本机忽略目录。新驱动使用 usb_role 类时，旧模块私有 status 可能显示 unavailable，须结合下面的实际角色和拓扑判断。

```sh
uname -r
getconf PAGESIZE
tr '\000' '\n' </proc/device-tree/compatible | grep -Fx apple,j210
for f in /sys/class/usb_role/*/role /sys/kernel/j210_usb_host/status /sys/kernel/j210_acc_pwr/control /sys/bus/usb/devices/*-0:1.0/usb*-port*/state; do
    if test -r "$f"; then printf '%s ' "$f"; cat "$f"; fi
done
lsusb
lsusb -t
```

预期页大小 16384。区分根 Hub、转接头内部 Hub、外置 Hub 和实际键盘。供电请求、外电在线、USB 端口电压分别记录。没有 usbutils 时记录缺项，不在只读阶段安装。

## 6. 有人值守的实验与恢复

**确认边界**：首次只读后，涉及 DFU、供电、刷写、分区或持久化变更前，向机主说明目标、恢复和风险并取得明确确认。首轮只规划临时 RAM 引导，保留原启动文件。风险包括 USB SSH 中断、死机、重启、未保存数据丢失、掉电和发热。RAM 引导也可能需要重新引导原系统。若需 Finder 还原，可能抹掉 Debian，必须另行确认。

1. 确认已有可恢复的启动包与备份，保存工作，验证 Wi-Fi SSH 独立可用。记录基线摘要。先在候选驱动 device 默认态复核内屏、触摸、无线和 USB SSH。任一退化先回到原启动包。
2. 使用有外电的相机转接头，直接接低功耗有线键盘。固定附件、方向、供电、内核、加载器和采样时间。先不接 DL-6950。通过独立 Wi-Fi 会话观察内核新增事件，不清日志。
3. 候选驱动提供经审查的有界会话接口后再请求 Host。参照 #559 将初试限制在一分钟内，设置超时自动退出，保留人工停止路径。旧 j210-host-switch.py 不可用于新角色类。实际启动命令和角色路径由候选构建确定，未完成前停在第 5 节。
4. A 组保持设备 client 选择值 1，B 组选择 host 值 4。两组执行相同的其余步骤。每次先完全恢复，控制变量不能靠在线改值实现。若保持 1 的对照路径未经安全评审，先用历史失败记录作参考，标注非严格对照。
5. 在同一采样窗口读取 lsusb、lsusb -t 和端口状态。可在另一终端运行 `journalctl -kf -n 0`，结束按 Ctrl-C。确认 USB HID 驱动绑定后，用空白临时文本窗口验证输入，报告只记成功或失败。若出现上游保护告警、反复重置或异常温升，立即停止。
6. 请求退出，检查主控解除、附件安全关闭、DWC2 与原 gadget 恢复。按需换回 Mac 数据线，核对同一启动内 USB SSH 可重新登录，Wi-Fi 仍工作。若切换异常但 Wi-Fi 可用，先看恢复状态，不重复写寄存器；失联时停止自动重试，按事先确认的恢复路径处理。

## 7. 结果定位

| 现象 | 下一步 |
|---|---|
| 两个根 Hub 均未出现 | 检查角色请求、绑定顺序、资源依赖和超时 |
| 只有根 Hub，端口未连接 | 核对插入后的路由、实际 VBUS、Power ACK、client 回读和探测顺序 |
| 连接后重置或描述符错误 | 查 PHY、IRQ、DART 故障。单列 m1n1 映射实验 |
| Hub 已枚举但无键盘 | 检查下游端口、线缆、供电、HID 配置和输入节点 |
| 有输入但回切失败 | 停止扩大测试，查 HCD 清理、client 恢复、DWC2 和 UDC |
| 键盘和回切都成功 | 复测两方向，再引入独立供电 Hub，最后接 DL-6950 |

## 8. 每次实验复制此表

| 记录项 | 实测 |
|---|---|
| 日期、J210、操作者、实验组、唯一变量 | 待填 |
| Linux / m1n1 / Orchard 提交、配置、镜像和 DTB 摘要 | 待填 |
| 附件类型、方向、外电、VBUS、温度、路由及 ACK | 待填 |
| client 低位、绑定时 PORTSC、两主控结果、速率、非根设备 | 待填 |
| HID 输入、断开与重连次数、同次启动 USB 和 Wi-Fi SSH | 待填 |
| 失败点、回滚结果、残留状态、下一个变量 | 待填 |

按[模板](TEST-REPORT.md)另存脱敏结论。不得上传原始日志、设备编号、按键正文、地址、凭据或镜像。DL-6950 出图和持续供电单独报告。
