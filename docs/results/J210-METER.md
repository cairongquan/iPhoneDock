# A12 性能面板和星轨试飞 · 2026-12-20

Codex 在 J210AP 实机 Debian ARM64 XFCE 登录桌面通过 USB SSH 检查机主本次 online 结果，按两项授权安装并验证用户程序和系统采集服务。7.3.0-rc1-orchard-apple-16k，20G81，AGX 上限 4，沿用[原 GPU 启动器](J210-SESSION-MEDIA.md)和温度保护，不改供电与驱动。未重启。上次新增 GLES VAO 四项各 120 帧通过，Firefox 位置 1 和重绑分别通过 120、140 帧，默认与位置 0 仍在第 3 帧失败。嵌套 XFCE Firefox 150 帧。无视频设备，ALSA 0 卡，整机退出 3。

## 入口与口径

XFCE 菜单搜索 A12，或在 iPad 的桌面终端执行 `gtk-launch j210-meter` 和 `gtk-launch j210-orbit`。拖动或方向键控制飞船穿过缺口，青色记录穿越，红色记录碰撞，Esc 或关闭窗口退出。FPS 只取星轨试飞最近 3 秒内上报的值，关闭后显示破折号。面板刷新约 1 秒，显示最近 60 次样本。CPU 用 /proc/stat 前八列总差值扣除 idle 和 iowait，频率来自 cpufreq，温度来自性能与能效簇，内存用 MemTotal 减 MemAvailable。

AGX 没有可用的 devfreq 和 fdinfo 引擎计时。专用 socket 按连接启动采集器，私有 tracefs 实例仅启用 drm_sched_job_run 和 done。按设备 206400000.gpu、agx 队列和 fence 配对，统计采样间隔中至少一个任务未完成的时间比例，重叠只算一次。含排队、同步和完成通知延迟，无法代表着色器执行占用或可用性能余量。只发送百分比、每秒任务和在途数，断连缺数显示破折号。空闲曾为 0%，游戏中连续三次约 9.7% 至 10.1%、110 至 112 任务/秒。非全程平均。

## 游戏测试与限制

原创 SDL2 游戏 800×600，X11 OpenGL，Zink Vulkan Apple A12，检查真实渲染节点与渲染器。两轮 30 秒自动演示均同时开面板，约每秒计算提交帧数，去掉首段，以下为分段平均和范围。未测显示扫描、输入延迟或稳定 60 FPS。

| 设置 | 平均 FPS | 分段最低至最高 |
|---|---:|---:|
| 请求垂直同步，加 60 FPS 上限 | 39.85 | 31.45 至 56.06 |
| 安装版仅软件限帧，仍为 GPU 绘制 | 40.70 | 27.69 至 54.91 |

第二轮及菜单启动的手动模式各 6 次窗口内容摘要均不同。手动模式在抓图期间曾显示 10 FPS，随后回到 34 至 54 FPS，原因待定位。Zink 提示缺 EXT_custom_border_color，未见内核 AGX 挂起。只证明此轻量游戏可运行。未验证其他游戏、默认全局加速或触摸精度。已结束游戏并保留面板。

## 安装、复核、恢复

[程序](../../tools/meter/install.py) 依赖现有 Debian GTK 3.24.49、PyGObject 3.50、Cairo、SDL2 2.32.4、systemd 和内核 tracefs，使用系统包，无第三方代码入库。经授权后主机在仓库根执行 `/usr/bin/python3 -B tools/meter/install.py`，已有文件会拒绝重复安装。先以 /run 临时配置验证，清除后部署持久文件。已验证 desktop-file-validate、gtk-launch、五个部署文件摘要、socket enabled/active。关闭面板 3 秒后只留监听，跟踪实例清空，重新打开恢复。未验证重启后的自动监听。面板不自启动。

撤销时先关闭两个应用，在 iPad 运行 `sudo systemctl disable --now j210-meter.socket`。仅删除本轮新增的 /etc/systemd/system/j210-meter.socket、/etc/systemd/system/j210-meter@.service、/usr/local/lib/j210-meter/collector.py、~/.local/share/j210-meter 下 panel.py 和 orbit.py、~/.local/share/applications 下 j210-meter.desktop 和 j210-orbit.desktop，再执行 `sudo systemctl daemon-reload`。保留 j210-gpu。

证据在本机 diagnostics/j210-install/216-online.json、demo216.log、demo216b.log、216-panel.png、216-live.png、216-game.png。复核 `/usr/bin/python3 -B tools/meter/test_meter.py`、`node tools/check.mjs` 和 `git diff --check`。下一步按同一场景分别测面板开关及有无截图的帧时间分布，复核触摸坐标和释放事件，再推进双功放保护、外设枚举及显示链路。保留[默认 WebGL 与硬解缺口](J210-VAO.md)。
