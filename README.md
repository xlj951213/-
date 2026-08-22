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

1. 查赏类数据时，先读 `tables-catalog.md`，按其中当前口径查询。
2. 根据数据校对并调整口径后，必须问你：后续是否按这次校对结果执行。你确认后才写回目录；未确认则下一问仍用原口径。
3. 新开 Agent 不会记得上一轮聊天，所以目录必须留在 `main` 上。
4. 真正跑 SQL 仍要公司内网 + `adhoc-config.json`（不要提交 git）。查询脚本在分支 `cursor/shang-lei-kanban-skill-f90a` / PR #1 的 `数据查询/`。Cloud Agent 没有内网时，只根据目录回答用哪张表、SQL 怎么写。

## 安全

本目录含内部 Hive 表名。这个 GitHub 仓库若是 Public，请改成 Private。Token 只放本地配置或环境变量。
