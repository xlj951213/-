# 查表时不要重新搜索

本仓库的表名、口径、权限已经写在 **`tables-catalog.md`**（机器可读版：`tables-catalog.json`）。

用户问「某张表 / 某个指标用哪张表 / 有没有 banner 表」时：

1. **只读** `tables-catalog.md`（必要时再读 `tables-catalog.json` 里对应一行）。
2. **不要** 拉取历史 Cloud Agent transcript、不要解析 `*.xlsx`、不要全库 grep 表名、不要 `SHOW TABLES` 探仓。
3. 目录里写了「口径缺失」或「无权限」的，直接按目录回答，不要再找一遍。
4. 真正跑数：用 `数据查询/scripts/adhoc.py` 提交 SQL。SQL 必须带分区 `log_date='yyyymmdd'`。只 SELECT 聚合结果，不要把明细灌进上下文。
5. Cloud Agent 解析不了 `berserker.bilibili.co` 时，只回答「该用哪张表、怎么写 SQL」，不要为了连库去扫网络或翻旧对话。

Token 凭证只放本地 `adhoc-config.json` 或环境变量，禁止写入 git / PR / 聊天。
