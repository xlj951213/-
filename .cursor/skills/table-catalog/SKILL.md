---
name: table-catalog
description: >-
  查赏类/魔力赏/一番赏 Hive 表名、口径、权限、频道页曝光、banner、弹窗该用哪张表。
  当用户提到查表、底表、表名、哪张表、曝光、转化、频道页、banner、弹窗、
  Hive、adhoc、数仓、魔力赏日报、人群、校对口径时使用。先读 tables-catalog.md；
  口径校对后必须确认是否沿用，不要重新搜索。
---

# 表目录（先读，再答）

1. 用户要查赏类数据时，先打开 `tables-catalog.md`。字段不够再读 `tables-catalog.json` 对应一行。
2. 用目录里的当前口径（`hive` / `filter` / `perm`）查询或回答。
3. 不要拉取历史 Agent 对话，不要解析 xlsx，不要全库搜索表名。
4. 若根据数据校对改了口径：列出原口径 vs 本次口径，并问用户「后续是否按这次校对结果执行」。同意后写回目录；未确认则不改目录、不把临时口径当默认。
5. 若要出数且本机有 `数据查询/scripts/adhoc.py` 和内网：写带 `log_date` 的聚合 SQL。Cloud Agent 无内网则只给 SQL。
6. Banner / 弹窗：目录已标明「口径缺失」，直接说缺资源位和埋点表，停止搜索。
