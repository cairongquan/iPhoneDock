# 第 293 轮 · 打开附件 bm3

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。本轮唯一变量是写入 `bm3`。供电和路由保持。未改 client。原始日志留在本机忽略目录 `diagnostics/293/`。

## 实测

写入 `bm3` 后回读 `on=1 bm3=1`。Tristar 仍为 `dx=0x1a`、`acc=0x03`、`status=0xe0`。主机节点尚未发布。

## 结论分层

- **bm3 写入通过**。
- **G903 枚举未测**。第 12 项不提升。

## 复核

```sh
node tools/check.mjs
git diff --check
```
