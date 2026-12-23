# 第 277 轮 · 专用 USB Host DTB 测试准备

2026-12-23 · Cursor · Mac 离线 · 第 12 项不提升。机主要求准备专用 DTB 测试。本轮未接机、未写入 `/boot`、未进 DFU、未改角色切换、未启用配件供电或 Tristar。

## 为什么不能直接引导第 274 轮测试 DTB

第 274 轮测试 DTB 来自固定内核源码树，不是日常已安装树。

| 产物 | 字节 | SHA-256 | PCIe | 日常节点 |
|---|---:|---|---|---|
| 第 274 轮测试 DTB | 56386 | `14f2f2ab9c2ef2543d3e587a6ca04aaf5941dfbb8bf6d1c83702b17c41adf6e8` | `disabled` | 无 WLAN 供电、无日常 ISP/IOMMU 增补 |
| 日常 `j210-gpu-dma` | 62304 | `b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191` | `okay` | 保留 Wi-Fi、MCA DMA，功放 I²C2 仍禁用 |

测试 DTB 又禁用了 `usbdev`。若用第 274 轮那份树启动，USB SSH 和 Wi-Fi 都会断，无法观察根 Hub。本轮因此另做专用启动树。

## 本轮唯一变量

以日常 `j210-gpu-dma` DTB 为底，只叠加：

- EHCI/OHCI `status = okay`
- `usbdev` `status = disabled`

其余日常属性保持不变。覆盖文件：[j210-usb-host-dtb.dtso](../../tools/peripherals/j210-usb-host-dtb.dtso)。主机资源沿用第 274 轮：`apple,t8020-ehci/ohci` + `generic-*`，AIC 446/447，DART 流 1/2，`ps_usb2host0`，`ausbphy0` 参数 3。

```sh
sh tools/peripherals/build-j210-usb-host-dtb.sh
```

| 产物 | 字节 | SHA-256 |
|---|---:|---|
| 日常基线 | 62304 | `b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191` |
| 专用测试 DTB `build/277/j210-usb-host-dtb.dtb` | 62946 | `93966525a7df2337b3504f74d1f11c457ebbe8a7fdc5717638c918e25013f15a` |

反查确认：主机节点 okay，`usbdev` disabled，PCIe 仍 okay，I²C2/I²C3 仍 disabled，无 Tristar，去掉新增节点和 `usbdev` 状态后与日常树一致。第一次覆盖未写总线 `#address-cells/#size-cells`，dtc 报 `reg` 长度告警。补上后告警消失，合并结果哈希未变，因为日常总线本身就是 2/2。

## 启动与安装准备

- 安装脚本：[install-usb-host-dtb.py](../../tools/peripherals/install-usb-host-dtb.py)。只追加 `j210-usb-host-dtb`，不改默认项和 `j210-gpu-dma`。本轮只做了假 `/boot` 离线测试，未拷到设备。
- 只读观察脚本：[usb-host-dtb-observe.py](../../tools/peripherals/usb-host-dtb-observe.py)。不切换角色，不写供电。
- 专用命令：`./iphonedock_test.sh usb-host-dtb`。当前只重建并核对产物，然后退出 2。不调用启动器，不进 DFU。
- 正式入口 `./iphonedock.sh` 不接受该参数。日常桌面仍用 `./iphonedock.sh desktop`。

## 结论分层

- **离线准备通过**：专用 DTB、安装脚本假树测试、启动命令拒绝实机启动，均已复核。
- **实机验证未做**：启动项未安装，设备未引导，根 Hub 未出现。
- 第 274 轮源码树测试 DTB 仍只作编译对照，不作为启动产物。

下一步须机主确认两件事：写入独立启动项，以及 DFU 内存启动。确认后才能把该命令改成真正引导。观察必须走 Wi-Fi SSH。回退仍用日常 `j210-gpu-dma`。

## 复核

```sh
node tools/check.mjs
git diff --check
sh tools/peripherals/build-j210-usb-host-dtb.sh
/usr/bin/python3 -B tools/peripherals/test_usb_host_dtb.py
sh tools/launch/test.sh
./iphonedock_test.sh usb-host-dtb
```
