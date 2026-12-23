# 第 295 轮 · 探测前选择 client 4

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。本轮唯一变量是把 T8020 usb-complex client 从 1 写成 4。主机节点尚未发布，控制器未绑定。未写 3。原始日志留在本机忽略目录 `diagnostics/295/`。

## 实测

写入前 client 为 `1`，EHCI/OHCI 缺失，主机数为 0。写入 `4` 后回读为 `4`。EHCI/OHCI 仍缺失。路由、供电和握手保持。

## 结论分层

- **client 选择通过**。
- **G903 枚举未测**。第 12 项不提升。
- 下一步发布 EHCI/OHCI 节点。

## 复核

```sh
node tools/check.mjs
git diff --check
```
