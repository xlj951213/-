# 数据查询技能包

通过 Berserker Adhoc V2 API 执行 SQL 查询，适用于巴小卡（或其他支持技能包的 AI Agent）。

## 快速开始

### 1. 申请 Token

访问 [https://bxk.bilibili.co/bxk-token](https://bxk.bilibili.co/bxk-token) 申请 Adhoc Token（登录 SSO 后可看到你的 username 和 token）

### 2. 安装配置

**方式一：交互式安装**（推荐）

```bash
bash install.sh
```

脚本会引导你输入 username、token 和 baseUrl，并自动生成 `adhoc-config.json`。

**方式二：手动配置**

```bash
cp adhoc-config.example.json adhoc-config.json
# 编辑 adhoc-config.json，替换占位符为真实信息
```

### 3. 验证

```bash
cat adhoc-config.json  # 确认配置正确
echo "SELECT 1" | python3 scripts/adhoc.py --config adhoc-config.json
```

## 使用方式

### 完整查询流程（提交 → 轮询 → 取结果）

```bash
echo "SELECT * FROM your_table WHERE log_date='20260401' LIMIT 10" | \
  python3 scripts/adhoc.py --config adhoc-config.json
```

### 仅提交查询（不等待结果）

```bash
echo "SELECT ..." | python3 scripts/adhoc.py --config adhoc-config.json --submit-only
```

### 独立操作（查状态/取结果/取消）

```bash
# 查状态
python3 scripts/adhoc.py --config adhoc-config.json --status 108990993

# 取结果
python3 scripts/adhoc.py --config adhoc-config.json --result 108990993

# 取消查询
python3 scripts/adhoc.py --config adhoc-config.json --cancel 108990993
```

### 引擎选择

```bash
# 默认 Presto（快速查询）
echo "SELECT ..." | python3 scripts/adhoc.py --config adhoc-config.json

# 指定 Spark（大数据量/复杂查询）
echo "SELECT ..." | python3 scripts/adhoc.py --config adhoc-config.json --engine 12

# 自动选择
echo "SELECT ..." | python3 scripts/adhoc.py --config adhoc-config.json --engine 19
```

## 约束条件

- **必须带时间分区**：天分区 `log_date='20260401'`，小时分区 `log_hour='2026040108'`
- **注意结果大小**：大数据集务必加 `LIMIT`
- **默认超时 600 秒**：可通过 `--timeout` 调整

## 目录结构

```
数据查询/
├── README.md                      # 本文件
├── install.sh                     # 交互式安装脚本
├── adhoc-config.example.json      # 配置示例（占位符）
├── adhoc-config.json              # 实际配置（你自己生成，不要提交到仓库）
├── SKILL.md                       # Agent 技能定义
├── icon.png                       # 技能图标
├── scripts/
│   └── adhoc.py                   # 核心执行脚本
└── references/
    └── api-reference.md           # API 完整文档
```

## 安全提示

⚠️ **重要**：

1. `adhoc-config.json` 包含你的敏感 Token，**不要**提交到代码仓库或分享给他人
2. 使用 `.gitignore` 排除该文件：
   ```
   adhoc-config.json
   ```
3. 分享该技能包时，请确保只包含 `adhoc-config.example.json`，不要泄露真实配置

## 集成到其他 Agent

1. 将整个 `数据查询/` 目录复制到目标 Agent 的技能包目录
2. 运行 `bash install.sh` 完成配置
3. Agent 需支持读取 `SKILL.md` 中的触发描述和使用指引

详见 `SKILL.md` 和 `references/api-reference.md`。

---

**申请 Token**：https://bxk.bilibili.co/bxk-token  
**维护者**：请根据实际情况更新此处信息
