# 第 228 轮 · J210 登录应用 GPU 与音频 DMA

2026-12-21，Codex，J210 / iPad11,1，Debian ARM64 7.3.0-rc1-orchard-apple-16k，项目 v0.3.8。Mac USB SSH 实机、隔离 Xvfb 和主机离线构建分别记录。承接[重启前审计](J210-GPU-AUDIO-227.md)，代码 e6bdd0d。结论为部分通过，未重启、未播放、未提升全局 GPU 或扬声器状态。

## 下次实机操作

先保存工作。按已有 Mac、辅助板和 DFU 引导流程准备后，在项目根目录运行 `./iphonedock_test.sh gpu-dma`。不要仅执行普通 reboot。新入口明确请求 j210-gpu-dma 并发送 GFX，等 USB SSH 后自动测试。保持登录桌面在前台。整机有未通过项时可能退出 3，先区分引导日志与测试报告。成功送出命令不能证明新内核配置已加载。引导阶段可能黑屏，失败保留日志并停止连试。下次按同一流程用 `./iphonedock_test.sh full` 回原整合项，AGX 故障可用 wifi-power 无 GFX 对照。普通 loader 默认与 full 不同。

1. 核对当前启动参数 j210.gpu_apps=1、运行树 MCA tx1a 指向 SIO 44、shim44 为真、I²C2 关闭、未开启 unsafe_speakers。模块未加载时单列，不能算保护已实现。
2. 查本轮 diagnostics/j210-install/launch-gpu-dma.log、full-result.log 和 full-result.json 时间及面板 GL 结果。已运行时可用 `./iphonedock_test.sh online`。面板环境 A12 只表示复制其图形环境运行 glxinfo 成功。仍须检查普通窗口、合成、浏览器连续画面及触摸和无线回归。
3. 若 DMA 属性缺失，先比对引导前后 SIO 的固件修订。若存在，仅证明路由配置。下一步核对 BCLK、GPIO 207、MAX98728 寄存器、反馈和限幅保护。不得加载 MAX98357A 代替、自动试音或用软件音量代替保护。

## 实机恢复及证据

- 已授权。USB 连接期间三路温度末次约 22.3、26.6、26.1 °C，未改电源或热保护。备份 /root/j210-recovery-228/config.tar 已对照，错误音频条目、modprobe、modules-load 和自动解除静音入口已移至其 disabled 子目录。原音频 DTB 留存无入口。loader.conf 恢复至原 Debian 备份，读回一致。未修改分区、原 full、内核或 initrd。备份含危险旧设置，勿整体复原。
- 卸载空闲的扬声器模块和 MAX98357A 后按默认配置重新载入声卡模块，unsafe_speakers 从 Y 到 N。无声卡，功放未绑定。MCA 六对 DAI、SIO 128 个 DMA 通道，SIO 44 空闲且传输字节为零。运行树无 dmas 和 apple,dma-configs。脱敏基线在忽略目录 diagnostics/j210-install/228-before-boot.log。
- 固定 full DTB 048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8。根据 22G100 ADT 和 OrchardLinux/linux 189dc4e4c75b911aa3a927b86d360fd8c15bf166 的 MCA/SIO 源码，仅加入 dmas、dma-names 和 apple,dma-configs。dtc 1.7.2 重建两次并对比完整排序树。首次缺 fdtput，改用逐行核验。新 DTB b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191。独立条目最后创建，原配置哈希和新增属性均读回。未启用 I²C2、未注册 PCM。
- 登录只对新参数生效。用户 .xsessionrc 增加精确参数条件，加载 ~/.local/share/j210-gpu/j210-login.sh，原文件备份为同目录 xsessionrc.before228。可用同目录 disable-login 文件禁用下次探测。脚本校验已装库、ICD、J210、AGX、频率限制和温度，探测失败不设置 GPU 环境。正常 full 不设置实验参数。此回退不覆盖探测成功后的应用故障。

## 图形结果

- 原登录 GLX 为 llvmpipe。项目固定 Asahi ICD 配合 Mesa 26.1.6 Zink，内屏 glxgears 300×240 约 5 秒 261 帧，驱动警告缺 EXT_custom_border_color。未验证全屏刷新。系统 Wayland 库缺 wl_display_dispatch_queue_timeout，必须保留项目配套库。
- 实屏 XFWM4 开 GLX 合成退出，已用临时用户服务恢复非合成 WM，use_compositing=false、vblank_mode=auto，Xorg、面板和 OpenCode 原进程仍在。Debian arm64 picom 12.5-1（MPL-2.0/MIT 等见包内 copyright，临时依赖 libconfig11 和 libev4t64，按 APT SHA256 核对）GLX 上下文失败，EGL 需要 GLSL 3.30，当前只有 1.20。临时版本覆盖仍有 EGL pixmap 绑定及 GLX XID 错误，未持久化。内核未见新增 AGX 卡死或 DART 故障。前台随后为登录界面，未绕过锁屏。
- 隔离 Xvfb 1536×2048 下模拟启动参数，XFCE 面板继承 zink 和 fcitx，GLX 指向 A12。显式软件和无显示负例回退通过。默认 Firefox 画布仍在第 3 帧读回全零，EGL 切换、Zink 同步、顺序及编译选项未解决，禁用 VAO 则初始化失败。临时测试配置与程序已清理。

## 复核

基础检查 `node tools/check.mjs`、`git diff --check`。回归 `sh tools/launch/test.sh`、`/usr/bin/python3 -B tools/full/test_full.py` 和 `/usr/bin/python3 -B tools/full/test_integration.py` 各 12 项 Python 测试通过。含本机缓存的额外检查 `sh tools/peripherals/build-mca-tx.sh`、`/usr/bin/python3 -B tools/full/run.py check` 通过。新启动项实机引导、登录继承、联合负载均待验。
