# J210 应用加速与媒体驱动 · 2026-12-20

机主与 Codex，J210AP Debian ARM64 XFCE 实机，7.3.0-rc1-orchard-apple-16k，20G81。沿用[原生绘制](J210-FULL-NATIVE.md)的 full 引导、USB SSH、功耗限制和依赖。未重启。只新增机主授权的用户级 GPU 环境。桌面部分通过，视频和内置音频未通过。

## 两个用户入口

通过 tools/full/install-session.py 安装校验过的 Orchard ICD 和三项依赖到 ~/.local/share/j210-gpu。依赖摘要在 tools/full/run.py。两个 .desktop 文件在 ~/.local/share/applications 下，分别为 j210-gpu-apps.desktop 和 j210-gpu-desktop.desktop。均通过 desktop-file-validate 和 gtk-launch。复核仅需在 full 引导的终端使用以下命令，不要重复安装。

~~~sh
python3 -B ~/.local/share/j210-gpu/gpu-session.py run glxinfo -B
python3 -B ~/.local/share/j210-gpu/gpu-session.py run glxgears -info -geometry 1024x768
~~~

- A12 GPU Applications（A12 GPU 应用启动器）打开独立 XFCE 应用查找器。确认其进程继承指定 ICD。直接启动的新 X11 进程可以使用 Zink，已有进程或 D-Bus 激活的应用可能不继承。普通 glxinfo 保持 llvmpipe。未替换登录、系统库和 Xorg。
- A12 GPU Desktop（A12 GPU 独立桌面）使用 Weston 14.0.2 X11 后端、Zink GL 合成器、独立 Wayland 套接字和终端。终端启动的 Wayland 客户端默认走软件路径。菜单打开后核对合成器日志、终端进程，软件 EGL 客户端的外层窗口六次采样均不同。未验收全局 XFCE 或浏览器硬件加速。
- 回退可关闭独立窗口，退出启动器打开的应用，保留普通 XFCE。若要卸载，只移除上述两个用户菜单文件与新增目录。卡死后停止提交，下次使用 wifi-power。

## 正反对照

首次 Zink 失败于未提供 DRI3，禁用 Kopper 后找不到合适 GLX visual。使用 LIBGL_KOPPER_DRI2=true、MESA_VK_WSI_DEBUG=sw，AGX 实际渲染，软件传送画面。设备缺 EXT_custom_border_color，可能存在边界纹理错误。Mesa 26.1.6 报告 OpenGL 兼容配置 2.1、GLES 2.0。未通过强制版本覆盖规避限制。

| 实测一次 | 结果 |
|---|---|
| glxgears 800×600 | 6 段各约 5 秒，54.857 至 59.806 FPS，15 份窗口像素摘要不同 |
| glxgears 1024×768 | 62 段共 310.1 秒、18275 帧，平均 58.93 FPS。150 份采样均不同。电池、性能簇、能效簇间隔采样最高 21.4、33.5、28.234 °C |
| Weston GL 与 Zink Wayland EGL | 两进程均打开 AGX 节点，应用约 56 FPS，外层画面 30 次摘要只有 1 种，失败。另测两种 gears 客户端也静帧。共享内存和软件 EGL 对照刷新正常。日志有 allocator 初始化警告 |
| 原生横屏 2048×1536 | 首次按竖屏窗口回读失败，改成运行时选择方向后，软件及 A12 各 24 帧通过，末帧 3145728 像素匹配。六进程重叠，Vulkan 子进程 974.38 ms，性能簇结束 52.25 °C。A2DP 双向服务仍在 |

GLX 计数来自应用报告，按约两秒间隔用 xwd 对测试窗口像素作本机摘要比较，未测面板逐帧扫描或触摸延迟。日志未见新 AGX 超时。下一步定位 Wayland 客户端缓冲区提交与实际呈现差异，再评估浏览器和更长混合负载。

## 板级检查

使用 Apple 22G100 J210 ADT 和原 [full](J210-FULL.md) DTB，离线运行 `/usr/bin/python3 -B tools/peripherals/j210-media-lab.py` 和 `/usr/bin/python3 -B tools/perf/avd-lab.py`。未部署实验树、未操作电源域或功放。

- AVD 复位引用 PMGR 0x84，AVD_SYS 寄存器偏移 0x803b8，父域 MMX 0x6c。AVD-DART 与 AVD-SYS-V 同指向 AVD_SYS。电压请求时序、子窗口和固件仍缺依据。运行树无 video-codec，模块别名无 T8020，未发现匹配的 AVD2 固件。新增 AVDc 头检查遵循[固定驱动](https://github.com/OrchardLinux/linux/blob/189dc4e4c75b911aa3a927b86d360fd8c15bf166/drivers/media/platform/apple/avd2/avd-drv.c)，格式通过不证明适配。H.264、HEVC 仍 no_video_device。下一步需要 T8020 固件与寄存器证据，不能直接强绑 T8027。
- 修正此前按 mca@ 搜索的脚本。实际符号指向 i2s@238400000，apple-mca 和 apple-sio-rtkit 已绑定，SIO 44 空闲，但缺 dmas、apple,dma-configs 和 tx1a 关联。核对 aud2 → pin1 与本机候选记录，禁用节点临时合并并回读通过。I²C 2 disabled，无 MAX98728 别名，无 ALSA 卡。下一步需要双功放驱动、时隙和保护参数，不能套用其他机型。详见[音频基础记录](J210-AV-OFFLINE.md)。
- 基础复核使用 `node tools/check.mjs`、`/usr/bin/python3 -B tools/full/test_full.py`、`/usr/bin/python3 -B tools/perf/test_perf.py`、`sh tools/launch/test.sh` 和 `git diff --check`。退出码 3 仍表示整机未通过。
