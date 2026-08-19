# 出清在线父品 / 明盒烂箱残箱 · 安装指南（v2）

Cursor Agent Skill：出清子品反查在线父品（**仅 SPU**）。

## 能力

| 流程 | 说明 | 脚本 |
|------|------|------|
| A 魔力赏 | 出清→在线魔力赏父品；含**业态/类目** | `scripts/query_online_parents.py` |
| B 明盒 | 出清→在架**一番赏/磁力赏**（**不含惊喜赏**）；一番赏烂箱、磁力赏残箱 | `scripts/query_minghe_lan_can.py` |

## 你需要什么

1. **Cursor** 桌面版  
2. **Python 3**（`python` / `python3`）  
3. **Adhoc Token**：https://bxk.bilibili.co/bxk-token  
4. 表权限（数据地图）：
   - `bi_mall.dim_clear_out_sku_list`
   - `bi_mall.item_blindbox_draw_expect_a_hr`
   - `bi_mall.dim_blindbox_item_onsale`
   - `bi_mall.dim_box_item_property`（魔力赏类目）
   - `bi_mall.dwd_ichiban_sub_sku_stock_a_d`
   - `bi_mall.dim_ichiban_iteminfo`
   - `bi_mall.dim_ichiban_sub_iteminfo`

## 安装（Windows）

1. 解压得到 `clearance-online-parent`
2. 拷到：

```text
%USERPROFILE%\.cursor\skills\clearance-online-parent
```

3. PowerShell：

```powershell
cd $env:USERPROFILE\.cursor\skills\clearance-online-parent
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

填 username / token。若已有 `adhoc-data-query` 配置可选择复用。

4. **重启 Cursor**，对话示例：
   - 「查昨天出清命中的在线魔力赏父品（要业态类目）」
   - 「查出清命中的一番赏烂箱、磁力赏残箱 SPU」

也可 `@clearance-online-parent`。

## macOS / Linux

```bash
mkdir -p ~/.cursor/skills
cp -R clearance-online-parent ~/.cursor/skills/
cd ~/.cursor/skills/clearance-online-parent
bash install.sh
```

## 验证

```powershell
cd $env:USERPROFILE\.cursor\skills\clearance-online-parent

# A 魔力赏（可先 --sql-only）
python scripts/query_online_parents.py --config adhoc-config.json --date 20260727 --sql-only

# B 明盒烂箱残箱
python scripts/query_minghe_lan_can.py --config adhoc-config.json --date 20260727 --sql-only
```

实跑（会写 Excel 到当前目录）：

```powershell
python scripts/query_online_parents.py --config adhoc-config.json --date 20260727
python scripts/query_minghe_lan_can.py --config adhoc-config.json --date 20260727
```

## 口径速记

- **粒度**：只交付 SPU  
- **魔力赏类目**：`blindbox_cate_name`（IP/3C/模型…）  
- **明盒业态**：仅一番赏、磁力赏（维表有惊喜赏但不纳入）  
- **烂箱**：一番赏，存在 A赏抽空的在架箱  
- **残箱**：磁力赏，存在头赏剩余/箱总剩余 &lt;15% 的在架箱（头赏=`sub_item_type=1`）

## 安全

- **不要**把带 token 的 `adhoc-config.json` 发群 / 提交 Git  
- 本安装包 zip **不含** token，同事各自申请

## 目录

```text
clearance-online-parent/
├── SKILL.md
├── INSTALL.md / README.md
├── install.ps1 / install.sh
├── adhoc-config.example.json
├── scripts/
│   ├── adhoc.py
│   ├── query_online_parents.py      # A 魔力赏
│   └── query_minghe_lan_can.py      # B 明盒烂箱残箱
└── references/
    ├── sql-templates.md
    └── minghe-lan-can.md
```
