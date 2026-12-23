# 第 267 轮 · USB Host 切换和下游连接定位

2026-12-23 · Codex · J210 / iPad11,1 · 第 12 项仍待研究。仅在 Mac 离线测试。沿用 Orchard Linux 7.3.0-rc1-orchard-apple-16k 的历史证据，未更新上游、编译模块或连接设备。无供电、温度或恢复实测。

## 证据与判断

- [254](J210-USB-HOST-254.md) 的灯泡证明当时端口有电。[258](J210-USB-HOST-258.md) 在附件供电请求开启、主机时钟运行、路由和握手都试过之后，仍无连接位或下游设备。UART 收包无法证明 USB 数据线通路。
- [265](J210-USB-HOST-265.md) 插回时两个端口都未连接，但当时没有加载附件供电和 i2c3 模块。[266](J210-USB-HOST-266.md) 仍是同一启动。两轮都不能代替供电和路由已知时的插拔对照。
- 优先定位转接头到 AUSB 的连接检测。当前没有证据判定是附件未上拉、路由问题还是 PHY 未检测到信号。先找连接事件，再看描述符、HID 和存储驱动。

## 本轮改动与复核

桌面检查通过后，切换前另连 Wi-Fi，核对 SSH 本地地址与返回路由属于无线接口。验证失败保留 USB 网卡。已在 host 时只读，切换后重读 DWC2、EHCI/OHCI 绑定。桌面命令成功只确认桌面和角色。脚本不自动开附件供电。

在仓库根目录运行以下离线测试。模拟 SSH 与临时 sysfs 覆盖无线失败、只读查询、角色切换、绑定不完整、根集线器排除、跨控制器过滤和多级设备。主机测试通过，实机枚举未复测。直连 GitHub 超时，改用系统 HTTPS 代理。

```sh
node tools/check.mjs
git diff --check
/usr/bin/python3 -B tools/full/test_desktop.py
/usr/bin/python3 -B tools/peripherals/test_host_observe.py
/usr/bin/python3 -B tools/peripherals/test_host_audit.py
sh tools/launch/test.sh
```

## 下一次单变量对照

1. 设备在线且有本地配对资料时，在 Mac 运行 `/usr/bin/python3 -B tools/full/desktop.py host-status`。只读，不启动桌面。保存脱敏摘要。核对 status、hosts、ports、downstream、interfaces。accessory_request 取自模块软件状态，unknown 表示不可读或模块缺失，1 也不能证明有 5 V。supplied 是系统电源输入。
2. 如需恢复附件供电，须先经机主明确确认。目标是核对转接头 VBUS，风险包括耗电、发热及掉电丢失未保存数据。保持 Wi-Fi SSH，异常写 off 或卸载附件模块。独立记录供电前后，路由未知时先只读核实，不同时改路由。禁止写 USB_CTL=3。
3. 已确认端口供电、方向和路由稳定后，保持转接头不动，仅插入已验证的低功耗有线 HID。用设备端 `python3 -B tools/peripherals/host-observe.py` 连续观察 90 秒，同步看内核新增事件，无需清日志。若端口一直未连接，优先用合适的 USB 分析仪对照同一套件在已知正常主机与 J210 上是否有上拉和总线复位。只读采样可能漏掉瞬态，不能据此判定硬件损坏。暂不重复扫描 mux 或 UART ACK。
4. J210 对应总线出现非根设备才算枚举进展。若只出现 hub，继续核对 HID 接口绑定和实际输入，再验证切回设备模式后的 SSH 重连。其他机型只作对照。
