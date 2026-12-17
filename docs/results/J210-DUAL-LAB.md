# J210 离线补验 · 双会话、模块解析与触摸计数

2026-12-17 · Codex · v0.3.5 后续实验。ARM64 Mac、无外部网卡的 Debian 13.8 ARM64 虚拟机、4 KiB 页、两个虚拟 CPU。三个独立的临时 APFS 克隆均已关机。未接入 iPad。无真实供电、温度或物理输出测试。不改变 M1/M2 或独立外屏验收。

## 实验结果

- 三轮均在同一 Debian 客户机中并行运行 Xvfb :91（1536×2048）和 :92（1920×1080）。同一非特权账户，独立 HOME、运行目录和 D-Bus 会话。各自启动 XFCE，确认窗口管理器和分辨率，交叉检查窗口标题，用 xdotool 分别向两个终端输入不同文本，检查各自回执，两边均完成才退出。两套会话不会自动形成跨屏拖动或触摸映射。Xvfb 禁止 TCP 监听。没有安装 VNC、测 USB 吞吐、测试真实 A12 或 HDMI。
- 第一轮枚举窗口时有 BadWindow，增加桌面启动后的等待，后两轮未再出现。最小化环境仍有 AT-SPI、会话管理和退出时的 xfconfd 警告。未验收无障碍及会话恢复。
- 取历史 ARM64 缓存的 apple_z2.ko，使用独立目录和测试版本名执行 depmod 及 modprobe -R，不加载模块。原始配置可解析 spi:j171a-touchscreen，未解析 spi:j210-touchscreen。加入项目候选规则后 J210 解析为 apple_z2，不相关别名未命中。三轮一致。不能推断真实系统的 udev 时序、绑定或供电成功。
- 第二、三轮在虚拟机中通过模拟 Type B 输入流测试。Mac 首次模拟测试因临时目录符号链接导致路径比较失败，规范化路径后通过。新增 SIO 与 SPI 平台节点状态检查，仅反映采样时绑定状态，不能倒推出早期加载顺序。

## 复现

项目根目录运行以下命令。最后一项需要本地 v031 的 modules.tar、v034 的 Debian 镜像与内核缓存，以及 macOS 虚拟化环境。仅使用自建可信缓存。

```sh
/usr/bin/python3 -B tools/touch/test_contacts.py
sh tools/touch/test-touch.sh
sh tools/touch/test-smc.sh
sh tools/desktop/dual/run.sh
```

每次新建 build/dual.*，控制台和 tablet.png、monitor.png 仅存本地。成功标记为 DUAL_KMOD_OK、DUAL_MT_OK、两条 DUAL_INPUT、DUAL_COMPLETE。

## 实机接续

1. 保持已有测试配置，先按 [SMC 调查](J210-SMC.md)采样。platform sio/spi 为 missing 时先核对运行时节点路径，unbound 时再检查依赖。
2. 仅在 J210 Debian 的已授权只读输入会话中用 python3 执行 [contacts.py](../../tools/touch/contacts.py)。初始双手离屏，10 秒内单指点按、双指滑动并全部抬起。工具只打开唯一符合板型、SPI 节点、apple-z2 驱动、直接多点属性的事件设备，不抢占输入。若权限不足、多个节点、事件丢失或设备断开，本轮不可判定。不要放宽全局输入权限。
3. contact_starts、contact_ends、mt_frames、peak、active_at_end 为观测窗口内的汇总。峰值按同步帧统计，末尾未抬手或采样期间丢帧时需重测。无活动不能单独证实硬件损坏。有活动再用[九点页](../../tools/touch/panel.html)复查落点。内核有事件但浏览器无触摸时优先查 libinput、X11 和浏览器指针类型。
4. 尚待验证同机资源占用、远程桌面编解码及 USB 实际带宽。桌面底座不改变现有触摸优先级。
