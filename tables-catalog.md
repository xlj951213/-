# 赏类表目录（查表只读本文件）

完整一行字段见 `tables-catalog.json`。本文件是给 Agent / 人看的短索引。

**取数通道**：Berserker Adhoc V2 → `数据查询/scripts/adhoc.py`（Presto `engine=15`）。  
**分区**：天表 `log_date='yyyymmdd'`；小时表再加 `log_hour`。属性维当天常无分区，改用昨天。  
**Cloud Agent**：公网解析不了 `berserker.bilibili.co`，只能答表名和 SQL，跑不出数。  
**禁止**：为找表去翻历史对话、解析 xlsx、全库 grep。

## 怎么用（一次一项）

用户每次只提一个数据需求。先在本文件里找能不能拉；找到就答这一项的表和字段，不要把下面整表都列出来。目录没有的，等用户同意后再找。

## 口径怎么改（必须确认）

查询这一项时，用下面「按问题找表」里的当前口径。

若用数据校对后要改过滤、字段或公式：

1. 写出「原口径」和「本次校对口径」。
2. 问用户：后续查询是否按这次校对结果执行？
3. **确认后**才改本文件（并同步 `tables-catalog.json`）；把变更记入下方「已确认口径」。
4. 未确认：本文件不动，这一轮数字仅供当次参考。

### 已确认口径

（还没有。用户确认某次校对后，按日期追加一行：指标 / 原口径 / 新口径 / 确认日期。）

## 按问题找表

| 你要问的 | 用这张表 | 关键过滤 / 口径 | 权限 |
|----------|----------|-----------------|------|
| 魔力赏 / 惊喜赏 曝光·点击·GMV·UV（全渠道） | `bi_mall.dwd_blindbox_flow_ord_a_d` | `item_type_cn`；曝光 `item_show_pv`；点击 `item_click_pv`；UV=`count(distinct mid)` where show>0 | 有权限 |
| 魔力赏**频道页**每日曝光 / 曝光人群 UV | 同上 | 必须加 `biz2`（示例值「商城魔力赏频道」，先 `DISTINCT biz2` 核对）。看板默认 SQL **没有** biz2，那是全渠道不是频道页 | 有权限 |
| 新老客访问 / 支付人群结构 | `bi_mall.ads_mall_box_flow_ord_d`；支付侧 `bi_mall.dws_mls_user_gmv_a` | 转化漏斗日表；新老客标识 | **无权限 · C4 暂不申请** |
| 实时曝光 UV | `bi_mall.dwd_blindbox_show_flow_ord_i_d` | 小时分区 | **无权限 · C4** |
| 一番赏 / 磁力赏 GMV | `bi_mall.dwd_ichiban_sub_ord_a_d` × `bi_mall.dim_ichiban_iteminfo` | `sale_type_name`；GMV=`pay_amt`；**无曝光，CTR/GPM 不适用** | 订单表 **无权限 · C4** |
| 魔力赏订单明细 | `bi_mall.dwd_blind_box_ord_mid_sku_a_d` | `pay_time` / `get_way` / `status` | **无权限 · C4** |
| 类目 / IP 维（魔力赏） | `bi_mall.dim_box_item_property` | `blindbox_cate_name`；`item_id` | 有权限 |
| 明盒类目维 | `bi_mall.dim_ichiban_iteminfo` | `ichiban_cate_name` | 看板在用 |
| 出清名单 → 在线父品 | `dim_clear_out_sku_list` × `item_blindbox_draw_expect_a_hr` × `dim_blindbox_item_onsale` | 小时表取当天 `max(log_hour)`；`is_lastest_version=1`（拼写 lastest） | 有权限 |
| 组盘配比 / 分层库存 | `bi_mall.item_blindbox_draw_expect_a_hr` | 同上 | 有权限 |
| **Banner 曝光转化** | **无** | 清单没有物理表、资源位 ID、埋点事件 | 口径缺失 |
| **弹窗 曝光转化** | **无** | 同上；历史「风影夺还篇弹窗」只做物料图，没有数 | 口径缺失 |

## 有权限（可写 SQL 等内网跑）

| Hive 表 | 用途 |
|---------|------|
| `bi_mall.dwd_blindbox_flow_ord_a_d` | 盲盒全链路流量（主事实，含 `biz1`/`biz2`） |
| `bi_mall.dim_calendardate_week` | 日期周维 |
| `bi_mall.dim_blindbox_item_onsale` | 可售商品日历 |
| `bi_mall.dim_box_item_property` | 魔力赏属性维 |
| `bi_mall.dim_blind_exchange_activity` | 合成进阶活动配置 |
| `bi_mall.bi_mkt_blindbox_coupon_send_gy` | 魔晶券枚举维 |
| `bi_mall.dwd_blindbox_virtual_exchange_ord_dicount_a_d` | 虚拟进阶魔晶/津贴分摊 |
| `bi_mall.dim_clear_out_sku_list` | 出清 SKU 名单 |
| `bi_mall.dwd_blind_box_accrual_deadline_item_a_d` | 商品维度出清/计提 |
| `bi_mall.ads_blind_mgt_delivery_daily_repo_a_d` | 出清目标进度 |
| `bi_mall.bi_blind_box_ord_mid_sku_gy` | 抽盒毛利率（观远） |
| `bi_mall.item_blindbox_draw_expect_a_hr` | 抽赏期望 / 组盘库存 |
| `bi_mall.dwd_blindbox_item_pool_a_d` | 组品库 |
| `bi_mall.mls_task_dim_config` | 玩法地图任务配置 |
| `bi_mall.ads_box_magic_crystal_a_d` | 魔晶领取/使用/发货（新老客） |
| `bi_mall.mls_wfdt_sign_huizong` | 玩法地图签到 |
| `bi_mall.dwd_blind_box_integral_exchange_a_d` | 积分商城兑换 |
| `bili_open.dwd_supply_trad_ord_sub_sku_overview_a_d` | 出库视角交易（未发货不在表） |
| `bili_open.dwd_mls_wo_grade_config_a_d` | 战令等级配置 |
| `bili_open.dwd_mls_wo_user_archive` | 战令用户进度 |
| `bili_open.ticket_activity_c_rights_all` | 活动权益发放记录 |

## 无权限 / C4（不要反复申请、不要搜替代表）

| Hive 表 | 用途 |
|---------|------|
| `bi_mall.ads_mall_box_flow_ord_d` | 转化漏斗、新老客访问 |
| `bi_mall.dws_mls_user_gmv_a` | 每日新老客支付 |
| `bi_mall.dwd_blindbox_show_flow_ord_i_d` | 实时曝光 |
| `bi_mall.dwd_flow_item_detail_i_d` | 商详页流量（不是 banner） |
| `bi_mall.dwd_blind_box_ord_mid_sku_a_d` | 魔力赏订单明细 |
| `bi_mall.dwd_ichiban_sub_ord_a_d` | 一番赏/明盒订单 |
| `bi_mall.dwd_blind_exchange_box_id_a_d` | 兑换中心记录 |
| `bi_mall.magic_crystal_coupon_code_grant` | 魔晶券领取流水 |
| `bi_mall.dim_blindbox_coupon_a_d` | 魔晶/津贴券维 |
| `bi_mall.dim_box_item_sku` | 子 SKU 维 |
| `bili_mall.dim_item_mall_a_d` | 商城商品维 |
| `bi_mall.dim_blind_box_exchange_subsku` | 进阶子品维 |
| `bi_mall.dwd_blind_exchange_item_a_d` | 进阶商品明细 |

## 只有中文 BI 名、还没有物理表

目标追踪、实时销售、核心数据自助、业务归因、FY26 大促流量、惊喜赏新增箱、明盒商品明细、购后返、定向券、权益卡、限制进魔、直播/UP/社群、一番赏库存、盒柜寄售、待履约、净毛利拆解、端盒风险用户。

## 看板业态口径（勿改）

| 业态 | 主表 | 指标 |
|------|------|------|
| 魔力赏 / 惊喜赏 | `dwd_blindbox_flow_ord_a_d.item_type_cn` | 曝光/点击/GMV/UV |
| 一番赏 / 磁力赏 | `dwd_ichiban_sub_ord_a_d` × `dim_ichiban_iteminfo.sale_type_name` | GMV=`pay_amt` |
| 烂箱 | 一番赏且箱内 A 赏 stock=0 | |
| 残箱 | 磁力赏头赏剩余/箱总剩余 < 15%；头赏 `sub_item_type=1` | |
