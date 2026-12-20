# J210 单独 GFX 引导对照

2026-12-20 · Codex · 机主确认[普通启动](J210-XORG-1220.md)桌面和触摸正常，同意 GPU 测试。经 Wi-Fi SSH 复核 J210AP、Xorg glamor disabled 和配置摘要，当前普通启动 GPU disabled。本轮仅完成 Mac 侧准备，未切换启动、未改驱动、未验收硬件。

保存工作后，按[原有接线与引导流程](../../HANDOFF.md)使用 `./iphonedock_test.sh gpu-test`。旧 gpu 保持禁用。实验可能黑屏或卡死，强制重启会丢失未保存数据。黑屏先保持 USB 连接，优先读取日志。若需恢复，按普通流程使用 `./iphonedock_test.sh wifi-power`。不重装、不更换诊断模块。

- 依赖 Mac 本地修补启动器、Node.js 20+、已缓存的 Apple 20G81 G11P 固件及本地 GFX 清单。摘要固定在 [gfx-data.mjs](../../tools/launch/gfx-data.mjs)。不分发固件。临时复制普通数据树，只替换 J210 的 boot.json，校验除了 GFX 输入和加载项以外其余字段一致。使用原 j210-wifi-power 项。启动器退出后清理临时目录。
- 主机逐文件比对仅一个差异。真实缓存与模拟启动器验证 J211 不变、退出码 37 透传和临时目录清理。清单多一个空格时拒绝启动。无缓存的新克隆可运行 `sh tools/launch/test.sh` 与 `node tools/check.mjs`。
- 真机启动后先查当前引导的内核日志、Xorg、SSH、触摸及 render 节点。出现超时或 wedged 即停止提交。只有启动健康才按[测试计划](J210-P2-1220.md)先测离屏再测窗口，分别记录渲染器、节点与像素。普通启动通过不能证明 GFX 已消除黑屏。
