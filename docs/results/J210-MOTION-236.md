# J210 窗口动画实验与发布前复核

2026-12-22 · Codex · v0.3.8 · M2 主机离线复核。未接机、未启动桌面、未改变供电或温控，没有设备恢复操作。30 项验收标准与驱动状态不变。

## 第 235 轮实验补记

目标是改善拖动、缩放和淡出。提交 5180bac 在隔离 X11 中缓存窗口纹理，通过 PRIME 与共享内存复制更新区域。[图层探针](../../tools/perf/layers.py)可比较整帧、缓存、逐次上传和裁剪。上一轮进度提到裁剪后两轮绘制加复制中位数约 4 ms，同时观察到嵌套 X11 长帧。上一轮未完成报告，缺少可复核的完整样本，不能将该耗时换算为内屏帧率或触摸延迟。

提交 d592f2a 收录 [Wayland 动画探针](../../tools/motion/slide.c)和[统计脚本](../../tools/motion/measure.py)。嵌套 Weston 工作区设置 16 ms 重绘窗口、缩放打开和淡出关闭。日常 XFCE 保留 [XPresent 基线](J210-DRAG-234.md)，未启用实验合成器。

## 第 236 轮主机验证

以下测试各运行一遍。Python 用例覆盖动画 4、桌面 3、整机逻辑 14、模拟集成 13、面板 8，合计 42 项通过。模拟集成会打印预设的失败场景，按测试进程退出状态判定。XFWM 回退及启动入口测试通过。

```sh
set -e
node tools/check.mjs
git diff --check
for t in tools/motion/test_motion.py tools/full/test_desktop.py tools/full/test_full.py tools/full/test_integration.py tools/meter/test_meter.py
do
  /usr/bin/python3 -B "$t"
done
sh tools/full/test-xfwm.sh
sh tools/launch/test.sh
```

本机另运行 `sh tools/peripherals/test-max98728.sh`，离线审计与禁用拓扑检查通过。该项依赖本地固件和设备树材料，不属于新克隆基础检查。功放反馈保护仍缺，未绑定或试音。

## 下次对照

主机缺少 wayland-scanner，两个 motion 脚本仅通过 shell 语法检查。先在隔离 Linux 构建目录复制 slide.c 与 build.sh，准备 C 编译器、Wayland 开发库、wayland-protocols 和 wayland-scanner，运行 `sh build.sh`。生成文件留在仓库外。

获准实机测试后，在 J210 私有临时目录放入 slide、motion 下的 measure.py 和 isolated.sh，以及 perf 下的 layers.py、linear.py、scene.py、shared_pixmap.py。确认已有 GPU 会话工具、Weston 与 Xvfb 后运行 `sh isolated.sh`。固定后端和渲染器比较重绘窗口，再固定窗口比较渲染器。记录呈现数、丢弃数、硬件完成标志、间隔中位数、P95 和超过 25 ms 次数。虚拟显示结果单列。进入日常桌面前须按第 234 轮相同采样方法复测，颜色正确、移动中位延迟降低且漏采不增加才考虑切换。

基础检查需要 Git 元数据。首次仅导出索引文件时 git ls-files 失败，复核改用独立 Git 克隆。
