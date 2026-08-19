# SQL 模板 · 出清子品 → 父品

将 `{LOG_DATE}` 换成 `yyyymmdd`，`{DATA_DATE}` 换成 `yyyy-MM-dd`，`{LOG_HOUR}` 换成当日最大小时（如 `23`）。

## 0. 查当日最大 log_hour

```sql
SELECT log_hour, COUNT(1) c
FROM bi_mall.item_blindbox_draw_expect_a_hr
WHERE log_date = '{LOG_DATE}'
  AND is_lastest_version = 1
GROUP BY 1
ORDER BY 1 DESC
LIMIT 5
```

## 1. 汇总（推荐先跑）

```sql
SELECT
  COUNT(1) pair_cnt,
  COUNT(DISTINCT c.sku_id) clear_sku_hit,
  COUNT(DISTINCT e.items_id) parent_spu_cnt,
  COUNT(DISTINCT CASE WHEN o.status = 1 THEN e.items_id END) online_parent_cnt
FROM bi_mall.dim_clear_out_sku_list c
JOIN bi_mall.item_blindbox_draw_expect_a_hr e
  ON CAST(e.sub_sku_id AS BIGINT) = CAST(c.sku_id AS BIGINT)
 AND e.log_date = '{LOG_DATE}'
 AND e.log_hour = '{LOG_HOUR}'
 AND e.is_lastest_version = 1
LEFT JOIN bi_mall.dim_blindbox_item_onsale o
  ON CAST(o.item_id AS BIGINT) = CAST(e.items_id AS BIGINT)
 AND o.log_date = '{LOG_DATE}'
 AND o.data_date = '{DATA_DATE}'
```

建议 `--engine 12`（Spark）。

## 2. 在线父品明细

```sql
SELECT
  e.items_id AS parent_spu,
  MAX(e.item_name) AS parent_name,
  MAX(e.on_sale_time) AS parent_on_sale_time,
  MAX(o.status) AS status,
  MAX(o.status_type) AS status_type,
  COUNT(DISTINCT c.sku_id) AS clear_sku_cnt
FROM bi_mall.dim_clear_out_sku_list c
JOIN bi_mall.item_blindbox_draw_expect_a_hr e
  ON CAST(e.sub_sku_id AS BIGINT) = CAST(c.sku_id AS BIGINT)
 AND e.log_date = '{LOG_DATE}'
 AND e.log_hour = '{LOG_HOUR}'
 AND e.is_lastest_version = 1
JOIN bi_mall.dim_blindbox_item_onsale o
  ON CAST(o.item_id AS BIGINT) = CAST(e.items_id AS BIGINT)
 AND o.log_date = '{LOG_DATE}'
 AND o.data_date = '{DATA_DATE}'
 AND o.status = 1
GROUP BY e.items_id
```

## 3. 全部父品（含非在线）

把上面 `JOIN onsale` 改成 `LEFT JOIN`，去掉 `o.status = 1`。

## 样例（20260727）

| 指标 | 值 |
|------|-----|
| 出清 SKU | 55839 |
| 命中组盘 | 23442 |
| 父品 SPU | 38861 |
| 在线父品 | 559 |
