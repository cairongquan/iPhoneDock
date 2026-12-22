# 第 242 轮 · Lightning 键盘与内屏触控实测

2026-12-22 · Codex 与机主 · J210 Debian ARM64，7.3.0-rc1-orchard-apple-16k。运行中切换 XFWM，不改启动项和持久偏好。仅 P0-B/C，扬声器暂缓。原始数据留在本机 diagnostics/242。

## USB 与恢复

1. 接线时用 [wifi-recovery.py](../../tools/full/wifi-recovery.py) 固定主机密钥、校验相同启动实例和 Wi-Fi 回程，重新建立独立 SSH 连接。拔掉数据线后通过 WLAN 运行电池测量与 USB 拓扑监测。USB gadget 的 configured 在断线后仍短暂保留，不能单独用作连通性证据。
2. 机主接入 Lightning 转 USB 适配器与键盘。[只读观察器](../../tools/peripherals/host-observe.py)在 90 秒窗口内每 0.5 秒读取拓扑。第 79 秒 gadget 状态变为 not attached。机主确认插入后复核，主机控制器绑定、角色开关、USB 总线设备和 USB 输入设备均为零。键盘枚举失败，未测存储、外接供电和边充边用。没有证据证明适配器已被 Tristar 识别。
3. 机主接回数据线后重新发现 USB 网卡，gadget configured、high-speed，USB 和 Wi-Fi SSH 都实测重新登录通过。这仅验证拔插恢复，未发生 Host 到 Device 的角色回切。

### 供电与角色分工

[原厂 ADT 审计](../../tools/peripherals/j210-host-audit.py)核对 i2c3 Tristar 的 dock 引用及四项功能。附件电源、开关、睡眠与 BM3 控制均指向 smc-pmu 的 rLD6，不同功能使用不同选择值。SPMI PMU 型号 D2652 不足以推断附件可按旧设备 LDO5 路径控制。实机未见对应命名的调压器。未写 SMC、充电寄存器或 USB 控制寄存器。

固定 Orchard Linux eb97d1fc1061942ea3bf63b3b0957dd81e3bf749，以下两个文件均为 GPL-2.0-only。依据[附件策略](https://github.com/OrchardLinux/linux/blob/eb97d1fc1061942ea3bf63b3b0957dd81e3bf749/drivers/power/supply/apple_tristar_accessory.c#L267-L278)实现独立的离线 ID 前缀分类，输入必须是已验证帧。未接入实机 IDBus。对应[角色驱动](https://github.com/OrchardLinux/linux/blob/eb97d1fc1061942ea3bf63b3b0957dd81e3bf749/drivers/usb/roles/apple-s8000-usb-role.c#L949-L960)的 EHCI/OHCI 路径要求旧款 s5l8960x 父节点。实机为 apple,t8020-usb-complex 和 simple-pm-bus，不能直接沿用旧 DMA 重映射。T8027 的 USB3 切换也不适用于本机。

## 桌面实测

Xorg modesetting，内屏 simpledrmdrmfb，旋转显示，glamor 关闭，未发现 RandR TearFree 开关。桌面保留 XPresent，应用 GL A12，11 个启动器正常。

### 电池

断开供电，通过 Wi-Fi SSH 执行 [power-window.py](../../tools/motion/power-window.py)。背光读数 1440，600 次移动，目标每秒 30 次，每段约 20 秒。每秒读取电池 power_now，去掉每段起始 4 个采样，取其余 16 个样本放电功率均值。

| 顺序 | off | XPresent | XPresent | off |
|---|---:|---:|---:|---:|
| 整机 W | 1.849 | 1.852 | 1.859 | 1.870 |

两种模式约 1.86 W，短测无法判定续航差异。没有把接线满电时的零读数算入。

### 实际触控与自动对照

每轮测试窗口为 1040×600。机主拖动条纹并点按色块。时间为 X 输入事件时间戳到合成层像素匹配，并非手指接触到发光。仅统计本窗口，不记录触点坐标。第二、三轮与首轮的绘制和采样规则不同，不能用来单独比较合成器。

| 测试 | 匹配 | 中位数 / P95 ms | 反馈 |
|---|---|---|---|
| off，分步绘制 | 6/13 | 作废 | 可见断裂或错位，拖动起点也计入按压，部分阻塞超过软超时 |
| XPresent，整块提交，指针事件 | 10/10 | 123.61 / 164.09 | 仍可见错位 |
| XPresent，XI2 直接触控、合并拖动、最多每秒 60 次条纹更新 | 10/10 | 110.26 / 181.08 | 机主反馈明显改善，未见错位 |
| XPresent，同绘制路径自动换色 | 10/10 | 49.82 / 66.63 | 从处理函数开始，无输入事件 |

XI2 人工操作从处理函数开始为 108.50 / 179.50 ms。只有 10 个样本，P95 对应最大值。两次改动并行，未分离各因素影响。最后一轮仅改善[测试窗口](../../tools/motion/touch-window.py)，没有修改 XFWM 或第三方应用的输入处理，不宣称全局无撕裂。保留 XPresent 默认值。

## 复核与下一步

新克隆可运行以下检查，18 项 Python 测试、XFWM 回退和仓库检查通过。依赖本机固定 ADT 与 DTB 的 test-wifi-power.py 及 build-host-draft.sh 也通过。

```sh
node tools/check.mjs
git diff --check
for test in tools/peripherals/test_host_audit.py tools/peripherals/test_host_observe.py tools/full/test_desktop.py tools/motion/test_motion.py tools/motion/test_window.py; do /usr/bin/python3 -B "$test" || exit 1; done
sh tools/full/test-xfwm.sh
```

1. USB 先核实 T8020 端口仲裁、DART 与 rLD6 的控制顺序和安全关闭条件，准备独立于充电控制的只读附件识别，再测 HID 枚举、角色回切和 SSH 恢复。接线时从 Mac 运行 /usr/bin/python3 -B tools/full/wifi-recovery.py。设备侧通过 Wi-Fi SSH 运行 python3 -B host-observe.py。
2. 桌面先固定 XI2 与绘制路径，单独对照拖动合并和刷新节奏。设备私有目录放入两个窗口脚本及 xfwm-compare.py，运行 DISPLAY=:0 J210_AUTO_COLOR=1 python3 -B touch-window.py 做自动对照，去掉 J210_AUTO_COLOR 才进行真人测试。跨应用与长时间验证通过后再考虑默认策略。
