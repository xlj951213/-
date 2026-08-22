---
name: table-catalog
description: >-
  查赏类/魔力赏/一番赏 Hive 表名、口径、权限、频道页曝光、banner、弹窗该用哪张表。
  当用户提到查表、底表、表名、哪张表、曝光、转化、频道页、banner、弹窗、
  Hive、adhoc、数仓、魔力赏日报、人群时使用。先读 tables-catalog.md，不要重新搜索。
---

# 表目录（先读，再答）

1. 打开仓库根目录 `tables-catalog.md`。指标→表 对照不够时，再读 `tables-catalog.json` 里对应一行。
2. 用目录里的 `hive` / `filter` / `perm` 直接回答。
3. 不要拉取历史 Agent 对话，不要解析 xlsx，不要全库搜索表名。
4. 若要出数且本机有 `数据查询/scripts/adhoc.py` 和内网：写带 `log_date` 的聚合 SQL，经脚本执行。Cloud Agent 无内网则只给 SQL。
5. Banner / 弹窗：目录已标明「口径缺失」，直接说缺资源位和埋点表，停止搜索。
