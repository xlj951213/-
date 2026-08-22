# 赏类表目录（少耗 token）

每次新开 Agent 问「某张表的数据」，默认会从空仓库重新翻历史对话和 Excel，token 会浪费在找表上，而不是查数。

**做法：把表索引放进仓库，Agent 只读这一份。**

| 文件 | 何时读 | 体积 |
|------|--------|------|
| `AGENTS.md`、`.cursor/rules/table-catalog.mdc` | 每轮自动带上 | 很短，只规定「先读目录、禁止再搜」 |
| `tables-catalog.md` | 用户问表 / 口径 / 权限时读一次 | 短索引 |
| `tables-catalog.json` | 需要对某一行的字段列表时再读 | 一行一张表 |
| 底表 Excel、历史 Cloud Agent 对话 | **不要读** | 一次就要几百 KB |

## 你这边怎么用

1. **把本 PR 合并进 `main`**。之后新开的 Cloud Agent 一进仓库就能看到目录，不必再搜旧对话。
2. （可选）Cursor → Settings → Rules 贴上下面这段，所有项目都生效：

```
查 B 站赏类表时，先读当前仓库的 tables-catalog.md。
不要拉取历史 Cloud Agent transcript，不要解析 xlsx，不要全库搜表名。
```

3. 同一条对话里连续追问，模型还记得上一轮读过的目录；**新开一个 Agent / 新 Chat 不会记得**，所以目录必须在仓库里，不能只靠聊天记录。
4. 真正跑 SQL 仍要公司内网 + `adhoc-config.json`（不要提交 git）。查询脚本在分支 `cursor/shang-lei-kanban-skill-f90a` / PR #1 的 `数据查询/`。Cloud Agent 没有内网，只能根据目录告诉你用哪张表、SQL 怎么写。

## 安全

本目录含内部 Hive 表名。这个 GitHub 仓库若是 Public，合并前请先改成 Private。Token 只放本地配置或环境变量。
