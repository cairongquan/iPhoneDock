# 第 245 轮 · USB Host 切换与端口观察

2026-12-23 · Cursor · J210 / iPad11,1，原生 Debian ARM64。机主确认转接头已插好，桌面正常。本轮经 Wi-Fi SSH 切换 Host。版本 v0.3.8，第 12 项在真实外设枚举前仍为待研究。原始日志留在本机忽略目录。

## 实测

Wi-Fi SSH 可达，本地桌面会话仍在。切换前角色为 device，gadget 为 not attached。电池在放电，外电离线，符合已离开 Mac 供电。

第一次写入 host 时，EHCI 曾启动并报告 1 个端口，但动态节点缺少 `name` 属性，模块找不到子节点并回滚，返回“无此设备”。修正节点名并改为复用 changeset 已创建的平台设备后，EHCI `239200000.ehci` 与 OHCI `239300000.ohci` 均绑定。`usb1`/`usb2` 根集线器出现，PHY `CFG0` 变为 host 调谐 `0x27373b53`，`usb2host0` 为 on，`usb2dev` 为 off。

随后连续读取 EHCI `PORTSC`，connect 一直为假，线状态为 SE0。总线上只有根集线器，没有下游 USB 设备。`/dev/input` 没有新增 USB HID。未写 `rLD6`。i2c0 至 i2c3 仍为 disabled，Tristar 未访问。

`of_node` 链接告警不影响根集线器注册。

## 本轮未做

- 未写入附件供电。
- 未启用 i2c3 或改 Tristar 路由。
- 未把角色切回 device，当前保持 host 以便继续观察。
- 未进 DFU，未重启。桌面保持可用。

## 复核

```sh
node tools/check.mjs
git diff --check
```

本轮基础检查通过。主机控制器绑定已实测，外设枚举未通过。

## 结论与下一步

J210 已进入 USB Host，EHCI/OHCI 根集线器工作。端口没有看到设备连接。请确认转接头的 USB 口上是否已经接着键盘、U 盘或供电 Hub。若已接着仍无连接，下一步只读核对附件供电和 Tristar，不直接写 `rLD6`。
