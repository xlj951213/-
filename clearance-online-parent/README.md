# clearance-online-parent（v2）

出清子品 → 在线父品（**仅 SPU**）

1. **魔力赏**：业态 + 类目 + 上架时间  
2. **明盒**：一番赏烂箱 / 磁力赏残箱（**不含惊喜赏**）

## 安装

见 **[INSTALL.md](INSTALL.md)**。

## 一键取数

```bash
# A 魔力赏
python scripts/query_online_parents.py --config adhoc-config.json --date 20260727

# B 明盒烂箱残箱
python scripts/query_minghe_lan_can.py --config adhoc-config.json --date 20260727
```
