# v0.3.4 · iPad mini 5 显示与 GPU 审计、Debian ARM64 桌面实测

2026-12-15 · iPad11,1 / J210 / T8020 · [任务](../../../TASKS.md) · [实验脚本](../../../tools/desktop/run.sh)

**已验证** Debian 13.8 在 Apple Silicon Mac 的无网虚拟机中独立启动，XFCE 接受键盘输入，OpenGL 程序能连续出图。**待真机验证** J210 的 Linux 引导、USB SSH、内屏输出、触控和 A12 GPU 加速。M1、M2 均未通过。本次未操作 iPad、开发板或内部存储。

![在 Debian ARM64 虚拟机内通过 XWD 抓取的 XFCE 终端、键盘回显和 GLX 齿轮窗口](xfce.png)

## 1. 图形研究

重点区分内屏扫描输出、窗口合成和 GPU 渲染。软件渲染的桌面可以通过显示控制器上屏，GPU 成功提交运算也不能单独证明桌面由 GPU 绘制。

| 层次 | 本机证据 | 结论 |
|---|---|---|
| 机型 | [J210 清单](https://github.com/OrchardLinux/orchard/blob/b6d337798657f324bb55ed71e36bf075d4be4501/devices/j210/device.toml) 标注 display、背光未测，gpu_desktop、touch 缺失。[官方设备页](https://orchardlinux.org/devices/ipad-mini-5-wi-fi/) 同样未验收 | 不借用 XR 或 iPad 8 的结果 |
| 启动帧缓冲 | 实际 Kbuild DTB 的 framebuffer@0 为 disabled，reg 全零。基线内建 DRM_SIMPLEDRM、FRAMEBUFFER_CONSOLE，包含 apple,extended-range-linear | 需运行时提供真实地址、尺寸、步幅和格式。静态零地址属于占位 |
| 内屏控制器 | DTB 的 display-pipe@230000000 匹配 apple,t8020-display-pipe。内建 DRM_APPLE_H11P，基线依赖 hilo 电源域 | 节点存在不能证明驱动接管成功 |
| GPU | CONFIG_DRM_AGX=m，150 个模块中有 agx.ko，二进制含 apple,t8020-agx。gpu@206400000 在交接前为 disabled | 当前最小恢复包未装入 AGX 模块。完整桌面还需匹配内核、模块、运行时设备树和 Mesa |
| 桌面 | Debian 内核为 4 KiB 页，Xvfb 仅有虚拟显示，无 renderD 节点，Mesa 25.0.7 使用 llvmpipe | 未验证 J210 的 16 KiB 内核、DRM 真机扫描输出或 GPU 性能 |

### AGX G11P 和 Mesa

1. 从本地固定 Linux 提交 [6f022a99 的 agx_drv.c](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/gpu/drm/agx/agx_drv.c#L845-L873) 追踪 probe。20G81 与 21B91 走不同的固件接口，后者进入独立 transport。识别失败存在默认选择，不能把默认值当成加载成功。设备清单的 22G100 与机主系统 23A355 也不能代替实际 GPU 固件身份。
2. 同一文件 [提交路径](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/gpu/drm/agx/agx_drv.c#L543-L554) 对未预留渲染资源的 iPad 后端返回 EOPNOTSUPP。J171 有专门的内存与电源初始化逻辑。不能仅根据 compute 结果、模块存在或 renderD 节点确认 J210 可渲染。
3. [Orchard 更新记录](https://orchardlinux.org/news/) 在 XR 上报告了 A12 的 Mesa OpenGL 桌面。[Mesa 76c6a306](https://github.com/OrchardLinux/mesa/commit/76c6a306ebae7435f33f3546e8f2b1ab5cf91d3b) 改动的是 G11 Vulkan 渲染的 tilebuffer 拷贝时机。这为同代硬件提供参考，不能推断 Debian 仓库里的 Mesa 已含相同移植或 J210 可用。
4. 保留软件渲染对照组。真机应记录对应 DRM 驱动与 render 节点映射、EGL/GL 实际 renderer、重复绘制及像素读回、同负载软件回退对比、复位与超时日志。若宣称桌面加速，另需证明合成器使用该 GPU。llvmpipe、softpipe、空队列或单纯齿轮窗口均不足以通过。

### H11P、背光和颜色

- [基线驱动](https://github.com/OrchardLinux/linux/blob/6f022a996b9d5a4696cd5aa183085788641af508/drivers/gpu/drm/tiny/apple-h11p.c#L65-L88) 仅将符合条件的启动扫描格式交给 H11P，且会检查当前输出与缓冲分配。对比 [3a428a61](https://github.com/OrchardLinux/linux/blob/3a428a61ff75714f06f3106294b65f74b3dd91d4/drivers/gpu/drm/tiny/apple-h11p.c#L167-L181)，T8020 仍列 0x055c8000、x8r8g8b8。T8027 的十位路径不能套用。J210 实际格式未知，需保留 simpledrm 回退，检查暗部灰阶和色偏。
- **发现版本错位。** 设备说明已经提到移除 hilo 硬依赖，但项目实编 DTB 的显示管线和启动帧缓冲仍引用该域。对比版 [公共设备树](https://github.com/OrchardLinux/linux/blob/3a428a61ff75714f06f3106294b65f74b3dd91d4/arch/arm64/boot/dts/apple/t8020-common.dtsi#L79-L90) 标为手动管理，并从两个消费者移除。上游说明不同板型交接状态不同。若卡在启动画面，优先核对该域和格式，避免直接归因于 GPU。
- 对比六份源码，J210 板级 DTS 与 iPad 公共 DTSI 逐字节相同，SoC、公共设备树、AGX、H11P 有变化。[再向前核对 24 次提交](https://github.com/OrchardLinux/linux/compare/3a428a61ff75714f06f3106294b65f74b3dd91d4...e8583e5ab7dd0b52ca7d9e94a1da6ac421dff239) 的 T8020 改动涉及 ISP 等，未见上述 J210 板级或两份图形驱动新增改动。未替换基线。下轮建议单独编译对比内核，保留同一用户空间。
- 真机验收先记录 active DT、显示驱动、模式、stride、背光读数，再做 RGB 色条、近黑灰阶、连续帧、休眠唤醒。先证实内屏显示，再测触控与加速。不能把 VM 截图计入内屏里程碑。

[源码和构建哈希](graphics.json) · [核对脚本](../../../tools/desktop/audit.py)。脚本读取本机 build/v031/offline.git、build/t03/bin/dtc、内核产物及 build/v034 中按对比提交保存的六个同名文件，运行 `/usr/bin/python3 tools/desktop/audit.py` 核对。上游源码不随仓库分发。

## 2. Debian 与 XFCE 实验

- 主机为 Apple Silicon macOS。使用 Virtualization.framework，临时 Alpine ARM64 构建来宾通过 virtiofs 读本地软件源，在 6 GiB 稀疏 ext4 文件中建立 Debian。随后直接以 Debian 自己的内核和 initrd 启动 APFS 磁盘副本。无外部网络、无 iPad 设备透传。测试来宾只共享专用脚本和结果目录，通过 systemd 执行测试后关机。
- 取 Debian trixie 13.8 ARM64 软件包索引，两镜像 SHA256 一致。缓存 357 个包，逐项按索引检查。[348 项安装清单](packages.tsv) 由 dpkg-query 输出。离线初装 debootstrap 未独立验证签名，以固定摘要为信任起点，随后在 Debian 内通过默认签名检查的 apt-get update、apt-get check 及 dpkg --audit。仅供实验，未配置生产更新源。
- 内核 6.12.117+deb13-arm64，4096 字节页。普通用户 desktop、Xvfb 1280×800×24、XFCE 4.20.1、xfwm4 4.20.0、Mesa 25.0.7、OpenGL 4.5。已装文泉驿字体，未做中文输入法验收。
- 验证会话、窗口管理器、面板、桌面进程、WM 属性。通过 xdotool 向真实终端键入命令并读回标记。检查 glxinfo、窗口可见性与两次 glxgears 窗口采样的差异。XWD 按实际像素位数及行跨度转 PNG。该项不测帧率。
- 首次抓取包名过滤遗漏波浪号，已修复。离线 APT 缺 Translation-en 后关闭翻译索引和按哈希寻址，未关闭 APT 签名检查。来宾曾缺 devpts，已调整绑定。初版截图误按 32 位取像素，已修正。
- **稳定性限制** 4 vCPU 测试曾在 kblockd 相关工作线程出现一次 corrupted stack end detected inside scheduler，根因未定。改为 2 vCPU、6 GiB RAM，[独立磁盘副本连续三次通过，另一次复用基础盘重新构建后也通过](checks.txt)。不能据此宣称长期稳定。精简环境有 AT-SPI 和终端 SESSION_MANAGER 警告，不影响本轮输入与出图，未验证辅助功能和会话恢复。

## 3. 复核

使用已准备好的本机缓存，从项目根目录执行。测试运行会替换专用 trial.img 和上次采样，保留基础 root.img。不要并行运行。脚本自动退出，无交互式远程桌面。

```sh
bash tools/desktop/run.sh
/usr/bin/python3 tools/preflight/report.py --verify
```

若需要重新构建，先准备 [ARM64 构建实验](../T03-J210-LAB.md) 中 build/v031 的 Alpine ISO、内核、initramfs、签名启动器和 APK 缓存。运行 `bash tools/desktop/build.sh`，再运行上方命令。构建脚本可复用已有基础盘。全新构建须用空的 build/v034 目录，依赖固定日期的索引、可用镜像、APFS 与 macOS 虚拟化。仓库不含磁盘、密钥和上游二进制。

结果在 build/v034/trial/desktop.png、exchange/versions.tsv（相对 trial）和 console.log。只将脱敏证据纳入 Git。原生系统仍需 J210 专用内核、匹配模块和设备端验收，不能把虚拟机磁盘直接写入 iPad。
