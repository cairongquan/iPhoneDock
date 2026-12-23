# 第 286 轮 · 打开附件 bm3

2026-12-23 · Cursor · J210 实机 Wi-Fi SSH · 第 12 项不提升。本轮唯一变量是写入 `acc_sw_ldobm3_en` 开启码。供电和路由保持。未改 client，未进 DFU。原始日志留在本机忽略目录 `diagnostics/286/`。

## 实测

写入 `bm3` 后回读 `on=1 bm3=1`，返回 0。连续约 5 秒观察，端口仍未连接，下游 0。Tristar 仍为 `dx=0xa1`、`acc=0x30`、`status=0xa0`。

## 结论分层

- **bm3 写入通过**。
- **G903 枚举未通过**。第 12 项不提升。

## 复核

```sh
node tools/check.mjs
git diff --check
```
