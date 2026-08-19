#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""查出清子品对应的魔力赏父品（默认可筛在线），导出 Excel。"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
ADHOC_PY = SCRIPT_DIR / "adhoc.py"


def eprint(*a):
    print(*a, file=sys.stderr)


def parse_date(s: str) -> tuple[str, str]:
    """Return (log_date yyyymmdd, data_date yyyy-MM-dd)."""
    s = s.strip().replace("-", "")
    if len(s) != 8 or not s.isdigit():
        raise SystemExit(f"日期格式错误，需要 yyyymmdd，收到: {s}")
    return s, f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def default_date() -> str:
    return (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")


def build_hour_sql(log_date: str) -> str:
    return f"""
SELECT log_hour, COUNT(1) c
FROM bi_mall.item_blindbox_draw_expect_a_hr
WHERE log_date = '{log_date}'
  AND is_lastest_version = 1
GROUP BY 1
ORDER BY 1 DESC
LIMIT 5
""".strip()


def build_summary_sql(log_date: str, data_date: str, log_hour: str) -> str:
    return f"""
SELECT
  COUNT(1) pair_cnt,
  COUNT(DISTINCT c.sku_id) clear_sku_hit,
  COUNT(DISTINCT e.items_id) parent_spu_cnt,
  COUNT(DISTINCT CASE WHEN o.status = 1 THEN e.items_id END) online_parent_cnt
FROM bi_mall.dim_clear_out_sku_list c
JOIN bi_mall.item_blindbox_draw_expect_a_hr e
  ON CAST(e.sub_sku_id AS BIGINT) = CAST(c.sku_id AS BIGINT)
 AND e.log_date = '{log_date}'
 AND e.log_hour = '{log_hour}'
 AND e.is_lastest_version = 1
LEFT JOIN bi_mall.dim_blindbox_item_onsale o
  ON CAST(o.item_id AS BIGINT) = CAST(e.items_id AS BIGINT)
 AND o.log_date = '{log_date}'
 AND o.data_date = '{data_date}'
""".strip()


def build_detail_sql(log_date: str, data_date: str, log_hour: str, online_only: bool) -> str:
    join_type = "JOIN" if online_only else "LEFT JOIN"
    status_filter = " AND o.status = 1" if online_only else ""
    return f"""
SELECT
  e.items_id AS parent_spu,
  MAX(e.item_name) AS parent_name,
  MAX(e.on_sale_time) AS parent_on_sale_time,
  MAX(o.status) AS status,
  MAX(o.status_type) AS status_type,
  COUNT(DISTINCT c.sku_id) AS clear_sku_cnt
FROM bi_mall.dim_clear_out_sku_list c
JOIN bi_mall.item_blindbox_draw_expect_a_hr e
  ON CAST(e.sub_sku_id AS BIGINT) = CAST(c.sku_id AS BIGINT)
 AND e.log_date = '{log_date}'
 AND e.log_hour = '{log_hour}'
 AND e.is_lastest_version = 1
{join_type} bi_mall.dim_blindbox_item_onsale o
  ON CAST(o.item_id AS BIGINT) = CAST(e.items_id AS BIGINT)
 AND o.log_date = '{log_date}'
 AND o.data_date = '{data_date}'
{status_filter}
GROUP BY e.items_id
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
    p = subprocess.run(
        cmd,
        input=sql.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
    )
    err = p.stderr.decode("utf-8", "replace")
    if err.strip():
        eprint(err.rstrip())
    out = p.stdout.decode("utf-8", "replace")
    i = out.find("{")
    if i < 0:
        raise SystemExit(f"Adhoc 无 JSON 输出:\n{out[:1000]}")
    data = json.loads(out[i:])
    if data.get("code") != 200:
        raise SystemExit(f"Adhoc 失败: {data}")
    payload = data.get("data")
    if not isinstance(payload, dict) or "result" not in payload:
        raise SystemExit(f"结果异常（可能查询失败或预览截断）: {data}")
    return payload


def fetch_cate_map(config: Path, log_date: str, parent_ids: list[str], timeout: int) -> dict[str, str]:
    """Batch lookup blindbox_cate_name from dim_box_item_property."""
    cate: dict[str, str] = {}
    batch = 800
    for i in range(0, len(parent_ids), batch):
        chunk = parent_ids[i : i + batch]
        if not chunk:
            continue
        inlist = ",".join(chunk)
        sql = f"""
SELECT CAST(item_id AS BIGINT) AS item_id, blindbox_cate_name
FROM bi_mall.dim_box_item_property
WHERE log_date='{log_date}'
  AND CAST(item_id AS BIGINT) IN ({inlist})
""".strip()
        eprint(f"补类目 {i+1}-{i+len(chunk)}/{len(parent_ids)}…")
        rows = run_adhoc(sql, config, 15, min(timeout, 300))["result"]
        for r in rows:
            cate[str(r["item_id"])] = r.get("blindbox_cate_name") or "未知"
    return cate


def export_xlsx(rows: list[dict], out_path: Path, meta: dict):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        eprint("未安装 openpyxl，正在 pip install…")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
        import openpyxl
        from openpyxl.styles import Font, PatternFill

    wb = openpyxl.Workbook()
    ws0 = wb.active
    ws0.title = "口径说明"
    for k, v in meta.items():
        ws0.append([k, v])
    ws0.column_dimensions["A"].width = 16
    ws0.column_dimensions["B"].width = 80

    ws = wb.create_sheet("魔力赏在线SPU", 1)
    headers = ["父品SPU", "父品名称", "业态", "类目", "上架时间", "状态", "含出清子SKU数"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E79")

    def sort_key(r):
        try:
            return (-int(r.get("clear_sku_cnt") or 0), str(r.get("parent_spu")))
        except Exception:
            return (0, str(r.get("parent_spu")))

    for r in sorted(rows, key=sort_key):
        ws.append(
            [
                r.get("parent_spu"),
                r.get("parent_name"),
                r.get("biz_type", "魔力赏"),
                r.get("cate_name", "未知"),
                r.get("parent_on_sale_time"),
                r.get("status_type") or r.get("status"),
                r.get("clear_sku_cnt"),
            ]
        )

    ws.column_dimensions["A"].width = 14
    ws.column_dimensions["B"].width = 55
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 10
    ws.column_dimensions["E"].width = 22
    ws.column_dimensions["F"].width = 12
    ws.column_dimensions["G"].width = 16
    wb.save(out_path)


def main():
    ap = argparse.ArgumentParser(description="出清子品 → 魔力赏父品（可筛在线，含业态/类目）")
    ap.add_argument("--config", default=str(SKILL_DIR / "adhoc-config.json"))
    ap.add_argument("--date", default=default_date(), help="数据日 yyyymmdd，默认昨天")
    ap.add_argument("--hour", default="", help="组盘表 log_hour，默认自动取当日最大")
    ap.add_argument("--all-parents", action="store_true", help="导出全部父品（含非在线）")
    ap.add_argument("--engine", type=int, default=12, help="15=Presto 12=Spark，默认12")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--sql-only", action="store_true", help="只打印 SQL")
    ap.add_argument("--skip-summary", action="store_true")
    ap.add_argument("--skip-cate", action="store_true", help="不查类目（更快）")
    ap.add_argument("-o", "--output", default="", help="输出 xlsx 路径")
    args = ap.parse_args()

    log_date, data_date = parse_date(args.date)
    online_only = not args.all_parents
    log_hour = args.hour.strip()

    if args.sql_only:
        if not log_hour:
            log_hour = "23"
            eprint(f"[sql-only] 未指定 hour，占位用 {log_hour}；实跑请先查最大 hour")
        print("-- hour probe\n" + build_hour_sql(log_date) + ";\n")
        print("-- summary\n" + build_summary_sql(log_date, data_date, log_hour) + ";\n")
        print("-- detail\n" + build_detail_sql(log_date, data_date, log_hour, online_only) + ";\n")
        return

    config = Path(args.config)
    if not config.is_file():
        raise SystemExit(
            f"缺少配置 {config}\n请复制 adhoc-config.example.json 为 adhoc-config.json 并填写 token。\n见 INSTALL.md"
        )
    if not ADHOC_PY.is_file():
        raise SystemExit(f"缺少 {ADHOC_PY}")

    if not log_hour:
        eprint("查询当日最大 log_hour…")
        hour_rows = run_adhoc(build_hour_sql(log_date), config, 15, min(args.timeout, 180))["result"]
        if not hour_rows:
            raise SystemExit(f"log_date={log_date} 无组盘小时分区，换一天再试")
        log_hour = str(hour_rows[0]["log_hour"]).zfill(2)
        eprint(f"使用 log_hour={log_hour}")

    summary = None
    if not args.skip_summary:
        eprint("跑汇总…")
        summary = run_adhoc(
            build_summary_sql(log_date, data_date, log_hour), config, args.engine, args.timeout
        )["result"][0]
        eprint(
            "汇总:",
            f"pair={summary.get('pair_cnt')}",
            f"hit_sku={summary.get('clear_sku_hit')}",
            f"parent={summary.get('parent_spu_cnt')}",
            f"online={summary.get('online_parent_cnt')}",
        )

    eprint("跑明细…")
    detail = run_adhoc(
        build_detail_sql(log_date, data_date, log_hour, online_only),
        config,
        args.engine,
        args.timeout,
    )
    rows = detail["result"]
    eprint(f"明细行数: {len(rows)}")

    cate_map: dict[str, str] = {}
    if not args.skip_cate and rows:
        ids = [str(r["parent_spu"]) for r in rows]
        cate_map = fetch_cate_map(config, log_date, ids, args.timeout)
    for r in rows:
        r["biz_type"] = "魔力赏"
        r["cate_name"] = cate_map.get(str(r["parent_spu"]), "未知" if not args.skip_cate else "")

    out = Path(args.output) if args.output else Path.cwd() / (
        f"出清_魔力赏在线SPU_{log_date}.xlsx"
    )
    meta = {
        "数据日 log_date": log_date,
        "可售日 data_date": data_date,
        "组盘 log_hour": log_hour,
        "业态": "魔力赏",
        "类目": "dim_box_item_property.blindbox_cate_name",
        "范围": "仅在线 status=1" if online_only else "全部父品（LEFT JOIN onsale）",
        "明细行数": len(rows),
    }
    if summary:
        meta["汇总 pair_cnt"] = summary.get("pair_cnt")
        meta["汇总 clear_sku_hit"] = summary.get("clear_sku_hit")
        meta["汇总 parent_spu_cnt"] = summary.get("parent_spu_cnt")
        meta["汇总 online_parent_cnt"] = summary.get("online_parent_cnt")

    export_xlsx(rows, out, meta)
    print(str(out.resolve()))


if __name__ == "__main__":
    main()
