#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""出清 × 一番赏烂箱 / 磁力赏残箱（仅输出 SPU，不含惊喜赏）。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
ADHOC_PY = SCRIPT_DIR / "adhoc.py"


def eprint(*a):
    print(*a, file=sys.stderr)


def parse_date(s: str) -> str:
    s = s.strip().replace("-", "")
    if len(s) != 8 or not s.isdigit():
        raise SystemExit(f"日期格式错误，需要 yyyymmdd，收到: {s}")
    return s


def default_date() -> str:
    return (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")


def build_box_sql(log_date: str) -> str:
    """箱级中间结果，脚本内再汇总成 SPU。"""
    return f"""
WITH clear AS (
  SELECT DISTINCT CAST(sku_id AS BIGINT) AS sku_id
  FROM bi_mall.dim_clear_out_sku_list
),
parent AS (
  SELECT
    CAST(item_id AS BIGINT) AS item_id,
    item_name,
    sale_type_name,
    ichiban_cate_name,
    CAST(status AS BIGINT) AS spu_status,
    on_sale_time
  FROM bi_mall.dim_ichiban_iteminfo
  WHERE log_date='{log_date}'
),
sub AS (
  SELECT
    CAST(item_id AS BIGINT) AS item_id,
    CAST(sub_sku_id AS BIGINT) AS sub_sku_id,
    group_name,
    CAST(sub_item_type AS BIGINT) AS sub_item_type
  FROM bi_mall.dim_ichiban_sub_iteminfo
  WHERE log_date='{log_date}'
),
stock AS (
  SELECT
    CAST(sale_item_id AS BIGINT) AS item_id,
    CAST(box_id AS BIGINT) AS box_id,
    CAST(sub_sku_id AS BIGINT) AS sub_sku_id,
    CAST(stock AS BIGINT) AS stock,
    CAST(is_sold_out AS BIGINT) AS is_sold_out
  FROM bi_mall.dwd_ichiban_sub_sku_stock_a_d
  WHERE log_date='{log_date}'
),
hit_spu AS (
  SELECT DISTINCT s.item_id
  FROM stock s
  JOIN clear c ON s.sub_sku_id=c.sku_id
  JOIN parent p ON s.item_id=p.item_id
  WHERE s.is_sold_out <> 1
    AND p.spu_status = 1
    AND p.sale_type_name IN ('一番赏','磁力赏')
),
box_agg AS (
  SELECT
    s.item_id,
    MAX(p.item_name) AS item_name,
    MAX(p.sale_type_name) AS biz_type,
    MAX(p.ichiban_cate_name) AS cate_name,
    MAX(p.on_sale_time) AS on_sale_time,
    s.box_id,
    SUM(s.stock) AS box_stock,
    SUM(CASE WHEN sub.group_name='A赏' THEN s.stock ELSE 0 END) AS a_stock,
    SUM(CASE WHEN sub.group_name='A赏' THEN 1 ELSE 0 END) AS a_rows,
    SUM(CASE WHEN sub.sub_item_type=1 THEN s.stock ELSE 0 END) AS head_stock,
    COUNT(DISTINCT CASE WHEN c.sku_id IS NOT NULL THEN s.sub_sku_id END) AS clear_sku_cnt
  FROM stock s
  JOIN hit_spu h ON s.item_id=h.item_id
  JOIN parent p ON s.item_id=p.item_id
  LEFT JOIN sub ON sub.item_id=s.item_id AND sub.sub_sku_id=s.sub_sku_id
  LEFT JOIN clear c ON c.sku_id=s.sub_sku_id
  WHERE s.is_sold_out <> 1
  GROUP BY s.item_id, s.box_id
)
SELECT
  item_id AS parent_spu,
  item_name AS parent_name,
  biz_type,
  cate_name,
  on_sale_time,
  box_id,
  box_stock,
  a_stock,
  head_stock,
  CASE WHEN box_stock>0 THEN ROUND(CAST(head_stock AS DOUBLE)/CAST(box_stock AS DOUBLE), 4) END AS head_remain_ratio,
  clear_sku_cnt,
  CASE WHEN biz_type='一番赏' AND a_rows>0 AND a_stock=0 THEN 1 ELSE 0 END AS is_lanxiang,
  CASE WHEN biz_type='磁力赏' AND box_stock>0
        AND CAST(head_stock AS DOUBLE)/CAST(box_stock AS DOUBLE) < 0.15 THEN 1 ELSE 0 END AS is_canxiang
FROM box_agg
""".strip()


def run_adhoc(sql: str, config: Path, engine: int, timeout: int) -> dict:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    cmd = [
        sys.executable,
        str(ADHOC_PY),
        "--config",
        str(config),
        "--engine",
        str(engine),
        "--timeout",
        str(timeout),
    ]
    p = subprocess.run(cmd, input=sql.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    err = p.stderr.decode("utf-8", "replace")
    if err.strip():
        eprint(err.rstrip())
    out = p.stdout.decode("utf-8", "replace")
    i = out.find("{")
    if i < 0:
        raise SystemExit(f"Adhoc 无 JSON:\n{out[:1000]}")
    data = json.loads(out[i:])
    if data.get("code") != 200:
        raise SystemExit(f"Adhoc 失败: {data}")
    payload = data.get("data")
    if not isinstance(payload, dict) or "result" not in payload:
        raise SystemExit(f"结果异常: {data}")
    return payload


def rollup_spu(box_rows: list[dict]) -> list[dict]:
    spu: dict[str, dict] = {}
    for r in box_rows:
        k = str(r["parent_spu"])
        if k not in spu:
            spu[k] = {
                "parent_spu": r["parent_spu"],
                "parent_name": r["parent_name"],
                "biz_type": r["biz_type"],
                "cate_name": r["cate_name"],
                "on_sale_time": r["on_sale_time"],
                "onshelf_box_cnt": 0,
                "lanxiang_box_cnt": 0,
                "canxiang_box_cnt": 0,
                "clear_sku_cnt": 0,
                "min_head_remain_ratio": None,
            }
        x = spu[k]
        x["onshelf_box_cnt"] += 1
        x["lanxiang_box_cnt"] += int(float(r.get("is_lanxiang") or 0))
        x["canxiang_box_cnt"] += int(float(r.get("is_canxiang") or 0))
        x["clear_sku_cnt"] = max(x["clear_sku_cnt"], int(float(r.get("clear_sku_cnt") or 0)))
        ratio = r.get("head_remain_ratio")
        if ratio not in (None, ""):
            rv = float(ratio)
            if x["min_head_remain_ratio"] is None or rv < x["min_head_remain_ratio"]:
                x["min_head_remain_ratio"] = rv
    for x in spu.values():
        x["has_lanxiang"] = 1 if x["lanxiang_box_cnt"] else 0
        x["has_canxiang"] = 1 if x["canxiang_box_cnt"] else 0
    return list(spu.values())


def export_xlsx(rows: list[dict], out_path: Path, meta: dict):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
        import openpyxl
        from openpyxl.styles import Font, PatternFill

    wb = openpyxl.Workbook()
    ws0 = wb.active
    ws0.title = "口径说明"
    for k, v in meta.items():
        ws0.append([k, v])

    def hdr(ws):
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E79")

    ws = wb.create_sheet("明盒在线SPU", 1)
    ws.append(
        [
            "父品SPU",
            "父品名称",
            "业态",
            "类目",
            "上架时间",
            "是否含烂箱",
            "是否含残箱",
            "出清子SKU数",
            "在架箱数",
            "烂箱箱数",
            "残箱箱数",
            "最小头赏剩余占比",
        ]
    )
    hdr(ws)
    for r in sorted(rows, key=lambda x: (-x["has_lanxiang"], -x["has_canxiang"], str(x["parent_spu"]))):
        ws.append(
            [
                r["parent_spu"],
                r["parent_name"],
                r["biz_type"],
                r["cate_name"],
                r["on_sale_time"],
                r["has_lanxiang"],
                r["has_canxiang"],
                r["clear_sku_cnt"],
                r["onshelf_box_cnt"],
                r["lanxiang_box_cnt"],
                r["canxiang_box_cnt"],
                r["min_head_remain_ratio"],
            ]
        )
    wb.save(out_path)


def main():
    ap = argparse.ArgumentParser(description="出清×一番赏烂箱/磁力赏残箱（仅SPU）")
    ap.add_argument("--config", default=str(SKILL_DIR / "adhoc-config.json"))
    ap.add_argument("--date", default=default_date(), help="yyyymmdd，默认昨天")
    ap.add_argument("--engine", type=int, default=12)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--sql-only", action="store_true")
    ap.add_argument("-o", "--output", default="")
    args = ap.parse_args()

    log_date = parse_date(args.date)
    sql = build_box_sql(log_date)
    if args.sql_only:
        print(sql)
        return

    config = Path(args.config)
    if not config.is_file():
        raise SystemExit(f"缺少配置 {config}，见 INSTALL.md")

    eprint("查询明盒在架箱（中间结果，交付只汇总 SPU）…")
    detail = run_adhoc(sql, config, args.engine, args.timeout)
    box_rows = detail["result"]
    eprint(f"在架箱行数: {len(box_rows)}")
    spu_rows = rollup_spu(box_rows)
    eprint(
        f"SPU: {len(spu_rows)} | 含烂箱 {sum(r['has_lanxiang'] for r in spu_rows)}"
        f" | 含残箱 {sum(r['has_canxiang'] for r in spu_rows)}"
    )

    out = Path(args.output) if args.output else Path.cwd() / f"出清_明盒烂箱残箱_SPU_{log_date}.xlsx"
    meta = {
        "数据日": log_date,
        "粒度": "仅 SPU（不分箱交付）",
        "明盒范围": "一番赏/磁力赏（不含惊喜赏）",
        "在架": "父品 status=1 且存在 is_sold_out<>1 的箱",
        "烂箱": "仅一番赏：存在 A赏配置且 A赏剩余=0 的在架箱",
        "残箱": "仅磁力赏：存在 头赏剩余/箱总剩余<15% 的在架箱；头赏=sub_item_type=1",
        "SPU数": len(spu_rows),
        "含烂箱SPU": sum(r["has_lanxiang"] for r in spu_rows),
        "含残箱SPU": sum(r["has_canxiang"] for r in spu_rows),
    }
    export_xlsx(spu_rows, out, meta)
    print(str(out.resolve()))


if __name__ == "__main__":
    main()
