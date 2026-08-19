# Adhoc 数据查询技能包 + 赏类看板

从「赏类看板」工作流单独打包的仓库：Cursor 数据查询技能 + 可本地启动的看板页面。不含 Token 和临时取数结果。

内部 Adhoc 接口与数仓表口径，仓库为 **Private**。

## 仓库里有什么

| 路径 | 作用 |
|---|---|
| `数据查询/` | 通过 Berserker Adhoc V2 提交 SQL（Presto / Spark）并取结果 |
| `clearance-online-parent/` | 出清子品反查在线父品（魔力赏；一番赏烂箱、磁力赏残箱） |
| `赏类看板/` | 魔力赏 / 惊喜赏 / 一番赏 / 磁力赏 日报·周报·活动·明盒看板 |

> 含内部 Adhoc 接口与数仓表口径。请把本仓库保持 **Private**；不要把 `adhoc-config.json` 或 Token 提交进来。

## 启动看板

不要直接打开 HTML。进入 `赏类看板/` 后：

1. 复制 `adhoc-config.example.json` → `adhoc-config.json`，填入自己的 username / token（[申请 Token](https://bxk.bilibili.co/bxk-token)）
2. 启动服务，浏览器打开 http://127.0.0.1:8765/
   - Windows：双击 `启动看板.bat`
   - Linux / macOS：`bash 启动看板.sh`
   - 无 Token 时也可以预览页面，但「一键取数填图」需要内网 `berserker.bilibili.co`

更完整的同事说明见 `赏类看板/同事使用说明.md`。

## 安装技能到 Cursor

```powershell
Copy-Item -Recurse .\数据查询 $env:USERPROFILE\.cursor\skills\
Copy-Item -Recurse .\clearance-online-parent $env:USERPROFILE\.cursor\skills\
Copy-Item -Recurse .\赏类看板 $env:USERPROFILE\.cursor\skills\
```

Linux / macOS：

```bash
mkdir -p ~/.cursor/skills
cp -R 数据查询 clearance-online-parent 赏类看板 ~/.cursor/skills/
```

技能目录同样需要各自的 `adhoc-config.json`（可从 example 复制，或复用已有配置）。

## 不要提交的内容

- `adhoc-config.json`（含个人 Token）
- `_tmp*`、CSV、查询导出结果

## 仓库结构

```text
adhoc-query-skills/
├── README.md
├── .gitignore
├── 数据查询/
├── clearance-online-parent/
└── 赏类看板/
    ├── 赏类三页看板.html
    ├── board_server.py
    ├── SKILL.md
    ├── 启动看板.bat
    ├── 启动看板.sh
    ├── 启动看板-局域网.bat
    ├── 启动看板-局域网.sh
    ├── 同事使用说明.md
    └── adhoc-config.example.json
```
