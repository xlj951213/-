# 赏类表目录（少耗 token）

每次新开 Agent 问「某张表的数据」，默认会从空仓库重新翻历史对话和 Excel，token 会浪费在找表上，而不是查数。

**做法：把表索引放进仓库，Agent 只读这一份。**

| 文件 | 何时读 | 体积 |
|------|--------|------|
| `AGENTS.md`、`.cursor/rules/table-catalog.mdc` | 每轮自动带上 | 先读目录；口径校对后须确认 |
| `tables-catalog.md` | 用户问表 / 口径 / 权限时读一次 | 短索引 |
| `tables-catalog.json` | 需要对某一行的字段列表时再读 | 一行一张表 |
| 底表 Excel、历史 Cloud Agent 对话 | **不要读** | 一次就要几百 KB |

## 默认查询规则

1. 你每次提**一项**需要的数据。Agent 只在 `tables-catalog.md` 里看有没有能拉的字段，不整表摊开。
2. 有：告诉你表名和字段。没有：说目录缺失，你点头后再去找。
3. 根据数据校对并改了口径后，必须问你：后续是否按这次结果执行。确认后才写回目录。
4. 真正跑 SQL 仍要公司内网 + `adhoc-config.json`（不要提交 git）。Cloud Agent 没有内网时，只回答用哪张表、哪个字段。

## 安全

本目录含内部 Hive 表名。这个 GitHub 仓库若是 Public，请改成 Private。Token 只放本地配置或环境变量。
