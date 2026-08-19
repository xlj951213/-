---
name: 数据查询
description: 通过 Berserker Adhoc V2 API 执行 SQL 查询并获取结果。当用户提到查数据、跑SQL、执行SQL、adhoc查询、presto查询、spark查询、查表、查Hive、数据查询、select语句、数仓查询、跑个查询、帮我查一下数据等场景时，使用此技能。即使用户只是给出了一段 SQL 或提到要从数据仓库获取数据，也应使用此技能。
---

# Adhoc Query

通过 Berserker Adhoc V2 API 提交 SQL 并获取查询结果。只做查询，不改写 SQL。

## 首次安装配置

**如果是首次使用该技能包，请按以下步骤配置：**

1. **获取 Token**  
   访问 https://bxk.bilibili.co/bxk-token 申请 Adhoc Token

2. **创建配置文件**  
   复制示例文件并填入真实信息：
   ```bash
   cp adhoc-config.example.json adhoc-config.json
   # 编辑 adhoc-config.json，替换 username 和 token
   ```

   或使用一键安装脚本（交互式填写）：
   ```bash
   bash install.sh
   ```

3. **验证配置**  
   ```bash
   cat adhoc-config.json  # 确认配置已正确填写
   ```

## 环境检查

脚本仅依赖 Python3 标准库，无需额外安装。首次使用确认配置文件存在：

```bash
cat adhoc-config.json
```

如果配置文件不存在或包含占位符，参考上方「首次安装配置」完成设置。

## 核心思路

接收用户的 SQL → 通过脚本提交执行 → 等待完成 → 返回结果数据。

```bash
# 完整流程：提交 → 轮询 → 取结果
echo "SELECT * FROM t WHERE log_date='20260401' LIMIT 10" | python3 ${CLAUDE_SKILL_DIR}/scripts/adhoc.py \
  --config ${CLAUDE_SKILL_DIR}/adhoc-config.json

# 仅提交（不等结果）
echo "SELECT ..." | python3 ${CLAUDE_SKILL_DIR}/scripts/adhoc.py \
  --config ${CLAUDE_SKILL_DIR}/adhoc-config.json --submit-only

# 查状态 / 取结果 / 取消
python3 ${CLAUDE_SKILL_DIR}/scripts/adhoc.py --config ${CLAUDE_SKILL_DIR}/adhoc-config.json --status 108990993
python3 ${CLAUDE_SKILL_DIR}/scripts/adhoc.py --config ${CLAUDE_SKILL_DIR}/adhoc-config.json --result 108990993
python3 ${CLAUDE_SKILL_DIR}/scripts/adhoc.py --config ${CLAUDE_SKILL_DIR}/adhoc-config.json --cancel 108990993
```

引擎类型通过 `--engine` 指定：15=Presto(默认，适合快速查询), 12=Spark(适合大数据量复杂查询)。

输出 JSON 到 stdout，进度信息到 stderr。

## 约束条件

- SQL必须要带时间分区，天分区是log_date, 格式为yyyymmdd，比如20260401, 小时分区是log_hour

## Gotchas

- 默认超时 600 秒，长查询可用 `--timeout` 调大
- 查询结果可能很大，注意 LIMIT
- API 返回的 `code: 200` 表示请求成功，status 接口的 `data` 直接是状态值整数（1=成功, 2=失败, 3=运行中, 4=排队中）

完整 API 说明见 `references/api-reference.md`。
