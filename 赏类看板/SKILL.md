---
name: 赏类看板
description: >-
  魔力赏 / 惊喜赏 / 一番赏 / 磁力赏 经营看板：日报、周报、活动、明盒（烂箱/残箱）。
  当用户提到赏类看板、经营看板、一键取数、魔力赏日报、惊喜赏周报、一番赏明盒、磁力赏残箱、
  启动看板、board_server 时使用此技能。
---

# 赏类经营看板

本地启动 HTML 看板，通过 Berserker Adhoc V2 一键取数填图。不要直接打开 HTML。

## 何时使用

- 用户要看赏类日报 / 周报 / 活动 / 明盒
- 用户说「启动看板」「一键取数填图」
- 需要魔力赏、惊喜赏流量成交，或一番赏/磁力赏订单与烂箱残箱

## 启动前

1. 确认本目录（或 `数据查询/`）有真实的 `adhoc-config.json`（不要用 example 占位符）
2. Token 申请：https://bxk.bilibili.co/bxk-token
3. 必须能访问公司内网 `https://berserker.bilibili.co`
4. 云端环境若解析不了该域名，只能预览页面，不能取数

```bash
cp adhoc-config.example.json adhoc-config.json
# 填写 username / token
```

也可用环境变量：`ADHOC_USERNAME`、`ADHOC_TOKEN`、`ADHOC_BASE_URL`、`ADHOC_CONFIG`。

## 启动

```bash
# Linux / macOS
bash 启动看板.sh

# 或
python3 -X utf8 board_server.py
```

Windows 双击 `启动看板.bat`。局域网分享用 `启动看板-局域网.bat` 或：

```bash
BOARD_HOST=0.0.0.0 python3 -X utf8 board_server.py
```

浏览器打开 http://127.0.0.1:8765/

## 使用步骤

1. 填锚点日 →「按锚点填本周」→「填 56 天趋势窗」
2. 类目可选；**属性维分区日**尽量用昨天（当天维表常未产出）
3. 「一键取数填图」
4. 右侧填「本周动作」→「生成 / 刷新周报文案」

## 口径（勿改）

| 业态 | 主表 | 指标 |
|------|------|------|
| 魔力赏 / 惊喜赏 | `dwd_blindbox_flow_ord_a_d.item_type_cn` | 曝光/点击/GMV/UV |
| 一番赏 / 磁力赏 | `dwd_ichiban_sub_ord_a_d` × `dim_ichiban_iteminfo.sale_type_name` | GMV=`pay_amt`，无曝光 |
| 烂箱 | 一番赏且箱内 A赏 stock=0 | |
| 残箱 | 磁力赏头赏剩余/箱总剩余 < 15%；头赏=`sub_item_type=1` | |

类目：魔力赏 `blindbox_cate_name`；明盒 `ichiban_cate_name`。分区模板见 `references/partition-tables.json`。

## Agent 工作流

1. 先读本文件和 `同事使用说明.md`
2. 检查配置是否存在且非占位符
3. 启动 `board_server.py`，把 URL 发给用户
4. 不要把 `adhoc-config.json` 或 Token 写入仓库、聊天记录或 PR
5. 取数失败时：先看是否内网不通、Token 无效、表权限缺失；属性维无分区则改昨天或去掉类目

## 相关技能

- `数据查询`：任意 Adhoc SQL
- `clearance-online-parent`：出清子品反查在线父品 / 烂箱残箱明细
