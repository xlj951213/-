---
name: clearance-online-parent
description: >-
  出清子品反查在线父品（仅SPU）：①魔力赏（业态/类目）；②一番赏烂箱、磁力赏残箱（不含惊喜赏）。
  Use when user mentions 出清父品、在线父品含出清、烂箱、残箱、一番赏出清、磁力赏出清、
  头赏剩余、明盒在架、clearance parent、lanxiang、canxiang。
---

# 出清子品 → 在线父品 / 烂箱残箱

## 两条流程

| 流程 | 业态 | 产出 |
|------|------|------|
| A 魔力赏在线父品 | 魔力赏 | 父品 SPU + **业态** + **类目** + 上架时间 |
| B 明盒烂箱/残箱 | 仅一番赏 / 磁力赏（**不含惊喜赏**） | **仅 SPU**；是否含烂箱/残箱 |

## 依赖表

- 出清：`bi_mall.dim_clear_out_sku_list`
- 魔力赏：`item_blindbox_draw_expect_a_hr`、`dim_blindbox_item_onsale`、`dim_box_item_property`（类目）
- 明盒：`dwd_ichiban_sub_sku_stock_a_d`、`dim_ichiban_iteminfo`、`dim_ichiban_sub_iteminfo`

Adhoc 配置见 [INSTALL.md](INSTALL.md)。

## 口径（勿改）

### 共同

- 出清键：`sku_id` = 子 SKU  
- 业态 + 类目 **两列都要**

### A 魔力赏

| 项 | 口径 |
|----|------|
| 业态 | 固定 `魔力赏` |
| 类目 | `dim_box_item_property.blindbox_cate_name`（IP/3C/模型…） |
| 在线 | `dim_blindbox_item_onsale`：`log_date` + `data_date` + `status=1` |
| 子→父 | `draw_expect.sub_sku_id`；`log_date` + 最大 `log_hour` + `is_lastest_version=1` |

### B 明盒（一番赏/磁力赏）

| 项 | 口径 |
|----|------|
| 业态 | `sale_type_name` ∈ **一番赏 / 磁力赏**（维表里虽有惊喜赏，明盒流程**排除**） |
| 类目 | `ichiban_cate_name` |
| 在架 | 父品 `status=1`，且存在箱 `is_sold_out <> 1`（判定用箱，**交付只出 SPU**） |
| 出清命中 | 库存 `sub_sku_id` ∈ 出清名单 |
| 烂箱 | **仅一番赏**：该 SPU 存在「有 A赏配置且 A赏 stock=0」的在架箱 → `是否含烂箱=1` |
| 残箱 | **仅磁力赏**：该 SPU 存在「头赏剩余/箱总剩余&lt;15%」的在架箱 → `是否含残箱=1`；头赏=`sub_item_type=1` |
| 粒度 | **仅 SPU**（不分箱交付） |

## 快速执行

```bash
# A 魔力赏在线父品（含业态/类目）
python scripts/query_online_parents.py --config adhoc-config.json --date 20260727

# B 明盒：一番赏烂箱 / 磁力赏残箱（仅 SPU，不含惊喜赏）
python scripts/query_minghe_lan_can.py --config adhoc-config.json --date 20260727

# 只打印 SQL
python scripts/query_online_parents.py --date 20260727 --sql-only
python scripts/query_minghe_lan_can.py --date 20260727 --sql-only
```

## Agent 工作流

1. 问清要 A / B / 两者；确认 `log_date`。  
2. A：跑 `query_online_parents.py`，补 `业态=魔力赏` + property 类目。  
3. B：按 [references/minghe-lan-can.md](references/minghe-lan-can.md) 出箱明细 + SPU 汇总 Excel。  
4. 交付汇总数字 + 文件路径；勿改口径。

## 更多

- 魔力赏 SQL：[references/sql-templates.md](references/sql-templates.md)  
- 明盒烂箱残箱：[references/minghe-lan-can.md](references/minghe-lan-can.md)  
- 安装：[INSTALL.md](INSTALL.md)
