# 明盒：出清 × 在架箱 → 烂箱 / 残箱

数据日将 `{LOG_DATE}` 换成 `yyyymmdd`。引擎建议 Spark（`--engine 12`）。

## 判定

- **明盒范围**：仅 `sale_type_name ∈ (一番赏, 磁力赏)`，**不含惊喜赏**（维表虽有惊喜赏行，本流程排除）
- 在架：父品 `status=1`，且存在箱 `is_sold_out <> 1`（箱仅用于判定）
- 类目：`ichiban_cate_name`
- 烂箱（一番赏）：存在在架箱，其 A赏配置行数>0 且 A赏 stock 合计=0 → SPU `是否含烂箱=1`
- 残箱（磁力赏）：存在在架箱，`head_stock/box_stock < 0.15` → SPU `是否含残箱=1`；`head_stock`=`sub_item_type=1`
- **交付粒度：仅 SPU**，不分箱

## 关联键

- `stock.sale_item_id` = `iteminfo.item_id`
- `stock.sub_sku_id` = `sub_iteminfo.sub_sku_id`
- `clear.sku_id` = `stock.sub_sku_id`

## 样例（20260727，仅 SPU）

| 指标 | 值 |
|------|-----|
| 明盒在线 SPU（出清命中） | 325（一番赏 266 + 磁力赏 59） |
| 含烂箱 SPU | 247 |
| 含残箱 SPU | 33 |

## 输出

一张「明盒在线 SPU」表：业态、类目、是否含烂箱、是否含残箱、出清子 SKU 数等。
