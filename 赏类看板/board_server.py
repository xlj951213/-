# -*- coding: utf-8 -*-
"""
赏类三页看板 · 本地取数服务（localhost）
- 浏览器打开 http://127.0.0.1:8765/
- 点「一键取数填图」自动跑 Adhoc，无需贴 SQL/JSON
Token 仅在本机 adhoc-config.json，不会进前端。
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

DIR = Path(__file__).resolve().parent
HTML_NAME = "赏类三页看板.html"
HOST = os.environ.get("BOARD_HOST", "127.0.0.1")
PORT = int(os.environ.get("BOARD_PORT", "8765"))


def config_candidates() -> list[Path]:
    home = Path.home()
    env_path = os.environ.get("ADHOC_CONFIG")
    paths: list[Path] = []
    if env_path:
        paths.append(Path(env_path))
    paths.extend(
        [
            DIR / "adhoc-config.json",
            DIR.parent / "数据查询" / "adhoc-config.json",
            DIR.parent / "clearance-online-parent" / "adhoc-config.json",
            home / ".cursor" / "skills" / "赏类看板" / "adhoc-config.json",
            home / ".cursor" / "skills" / "数据查询" / "adhoc-config.json",
            home / ".cursor" / "skills" / "adhoc-data-query" / "adhoc-config.json",
            home / ".cursor" / "skills" / "clearance-online-parent" / "adhoc-config.json",
            Path("/workspace/.cursor/skills/赏类看板/adhoc-config.json"),
            Path("/workspace/.cursor/skills/数据查询/adhoc-config.json"),
            Path(r"C:\Users\v_xielinjiang\.cursor\skills\数据查询\adhoc-config.json"),
            Path(r"C:\Users\v_xielinjiang\.cursor\skills\adhoc-data-query\adhoc-config.json"),
            Path(r"C:\Users\v_xielinjiang\.cursor\skills\clearance-online-parent\adhoc-config.json"),
        ]
    )
    seen: set[str] = set()
    uniq: list[Path] = []
    for p in paths:
        key = str(p)
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)
    return uniq


def resolve_config_path() -> Path:
    for p in config_candidates():
        if p.exists():
            return p
    raise FileNotFoundError(
        "未找到 adhoc-config.json。请复制 adhoc-config.example.json 为 adhoc-config.json，"
        "填入自己的 username / token（https://bxk.bilibili.co/bxk-token ）。"
        "也可设置环境变量 ADHOC_USERNAME / ADHOC_TOKEN，或 ADHOC_CONFIG 指向配置文件。"
    )


def load_config_from_env():
    user = os.environ.get("ADHOC_USERNAME") or os.environ.get("ADHOC_USER")
    token = os.environ.get("ADHOC_TOKEN")
    if not user or not token or "替换" in str(token):
        return None
    return {
        "username": user,
        "token": token,
        "baseUrl": os.environ.get("ADHOC_BASE_URL") or "https://berserker.bilibili.co",
        "_source": "environment",
    }


def load_config():
    env_cfg = load_config_from_env()
    if env_cfg:
        print("使用配置: 环境变量 ADHOC_USERNAME / ADHOC_TOKEN", flush=True)
        return env_cfg
    path = resolve_config_path()
    print(f"使用配置: {path}", flush=True)
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if not cfg.get("username") or not cfg.get("token") or "替换" in str(cfg.get("token")):
        raise ValueError("请在 adhoc-config.json 填写真实的 username 与 Adhoc token")
    if not cfg.get("baseUrl"):
        cfg["baseUrl"] = "https://berserker.bilibili.co"
    return cfg


def api_request(url, config, method="GET", data=None, timeout=60):
    headers = {
        "Adhoc-Username": config["username"],
        "Adhoc-Token": config["token"],
        "Content-Type": "application/json",
    }
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace") if e.fp else str(e)
        return {"code": e.code, "msg": err}
    except Exception as e:
        return {"code": -1, "msg": str(e)}


def run_sql(sql: str, config: dict, engine: int = 15, timeout: int = 600) -> dict:
    base = config["baseUrl"]
    resp = api_request(
        f"{base}/api/adhoc/outer/v2/sql/execute",
        config,
        method="POST",
        data={"sqlCommand": sql, "engineType": engine},
    )
    if resp.get("code") != 200:
        return resp
    query_id = resp["data"]["queryId"]
    elapsed = 0
    interval = 8
    while elapsed < timeout:
        st = api_request(f"{base}/api/adhoc/outer/v2/sql/status/{query_id}", config)
        if st.get("code") != 200:
            return st
        data = st.get("data")
        status = data if isinstance(data, int) else (data or {}).get("status")
        print(f"  [{elapsed}s] query {query_id} status={status}", flush=True)
        if status == 1:
            return api_request(f"{base}/api/adhoc/outer/v2/sql/result/{query_id}", config)
        if status == 2:
            return {"code": -1, "msg": f"查询失败 queryId={query_id}", "status": st}
        time.sleep(interval)
        elapsed += interval
    return {"code": -1, "msg": f"超时 {timeout}s queryId={query_id}"}


def to_log(iso: str) -> str:
    return iso.replace("-", "")


def cate_clause(cates, alias="p"):
    if not cates:
        return ""
    lst = ", ".join("'" + c.replace("'", "") + "'" for c in cates)
    return f" AND {alias}.blindbox_cate_name IN ({lst})"


def ichiban_cate_clause(cates, alias="p"):
    """明盒类目字段为 ichiban_cate_name（与魔力赏 blindbox_cate_name 不同）。"""
    if not cates:
        return ""
    lst = ", ".join("'" + c.replace("'", "") + "'" for c in cates)
    return f" AND {alias}.ichiban_cate_name IN ({lst})"


def parse_log_date(s: str) -> datetime:
    s = to_log(s)
    return datetime.strptime(s, "%Y%m%d")


def resolve_dim_date(config: dict, preferred_iso: str, need_cate: bool) -> tuple[str, str]:
    """属性维分区可能尚未产出（如今天）。勾选类目时必须落到有数分区，否则结果会是 0 行。"""
    preferred = to_log(preferred_iso)
    if not need_cate:
        return preferred, ""
    warnings = []
    d0 = parse_log_date(preferred)
    for i in range(0, 14):
        d = d0 - timedelta(days=i)
        logd = d.strftime("%Y%m%d")
        resp = run_sql(
            f"SELECT COUNT(1) c FROM bi_mall.dim_box_item_property WHERE log_date='{logd}'",
            config,
            timeout=120,
        )
        if resp.get("code") != 200:
            continue
        rows = (resp.get("data") or {}).get("result") or []
        cnt = int(rows[0].get("c") or 0) if rows else 0
        if cnt > 0:
            if i > 0:
                warnings.append(f"属性维 {preferred} 无数据，已自动改用 {logd}（有 {cnt} 行）")
            return logd, "; ".join(warnings)
    raise RuntimeError(
        f"属性维 dim_box_item_property 在 {preferred} 及往前 14 天均无分区数据，无法按类目筛选。请换 dimDate 或去掉类目勾选。"
    )


def build_from_sql(biz: str, start: str, end: str, dim: str, cates, spus=None, period_tag=None) -> str:
    """无类目时不 JOIN 属性维；有类目才 JOIN（dim 须有数）。"""
    spu = ""
    if spus:
        ids = ", ".join("'" + s.replace("'", "") + "'" for s in spus)
        spu = f" AND CAST(f.item_id AS VARCHAR) IN ({ids})"

    select_tag = f"  '{period_tag}' AS period_tag,\n" if period_tag else ""
    if period_tag:
        head = f"""SELECT
{select_tag}  '{biz}' AS biz,
  CAST(SUM(f.item_show_pv) AS BIGINT) AS show_pv,
  CAST(SUM(f.item_click_pv) AS BIGINT) AS click_pv,
  CAST(SUM(f.gmv) AS DOUBLE) AS gmv,
  CAST(SUM(COALESCE(f.ord_sku_num,0)) AS BIGINT) AS ord_sku_num,
  COUNT(DISTINCT CASE WHEN COALESCE(f.item_show_pv,0) > 0 THEN f.mid END) AS show_uv,
  COUNT(DISTINCT CASE WHEN COALESCE(f.gmv,0) > 0 OR COALESCE(f.ord_sku_num,0) > 0 THEN f.mid END) AS buyer_cnt
"""
        group_by = "GROUP BY 1, 2"
    else:
        head = f"""SELECT
  '{biz}' AS biz,
  f.log_date,
  CAST(SUM(f.item_show_pv) AS BIGINT) AS show_pv,
  CAST(SUM(f.item_click_pv) AS BIGINT) AS click_pv,
  CAST(SUM(f.gmv) AS DOUBLE) AS gmv,
  CAST(SUM(COALESCE(f.ord_sku_num,0)) AS BIGINT) AS ord_sku_num,
  CAST(SUM(COALESCE(f.order_cnt,0)) AS BIGINT) AS order_cnt,
  COUNT(DISTINCT CASE WHEN COALESCE(f.item_show_pv,0) > 0 THEN f.mid END) AS show_uv,
  COUNT(DISTINCT CASE WHEN COALESCE(f.gmv,0) > 0 OR COALESCE(f.ord_sku_num,0) > 0 THEN f.mid END) AS buyer_cnt
"""
        group_by = "GROUP BY 1, 2"

    if cates:
        cate = cate_clause(cates)
        return f"""
{head}FROM bi_mall.dwd_blindbox_flow_ord_a_d f
INNER JOIN bi_mall.dim_box_item_property p
  ON CAST(f.item_id AS VARCHAR) = CAST(p.item_id AS VARCHAR)
 AND p.log_date = '{dim}'
WHERE f.log_date BETWEEN '{start}' AND '{end}'
  AND f.item_type_cn = '{biz}'
  {cate}{spu}
{group_by}
""".strip()

    return f"""
{head}FROM bi_mall.dwd_blindbox_flow_ord_a_d f
WHERE f.log_date BETWEEN '{start}' AND '{end}'
  AND f.item_type_cn = '{biz}'
  {spu}
{group_by}
""".strip()


def trend_sql(biz: str, start: str, end: str, dim: str, cates, spus=None) -> str:
    return build_from_sql(biz, start, end, dim, cates, spus, period_tag=None)


def period_sql(biz: str, start: str, end: str, dim: str, tag: str, cates, spus=None) -> str:
    return build_from_sql(biz, start, end, dim, cates, spus, period_tag=tag)


def build_minghe_order_sql(
    biz: str, start: str, end: str, dim: str, cates, spus=None, period_tag=None
) -> str:
    """一番赏/磁力赏订单趋势或区间汇总（底表：dwd_ichiban_sub_ord_a_d × dim_ichiban_iteminfo）。

    无流量曝光字段，show/click/uv 置 0；GMV 用 pay_amt，件数用 sku_num。
    """
    spu = ""
    if spus:
        ids = ", ".join("'" + s.replace("'", "") + "'" for s in spus)
        spu = f" AND CAST(o.item_id AS VARCHAR) IN ({ids})"
    cate = ichiban_cate_clause(cates, "p")
    select_tag = f"  '{period_tag}' AS period_tag,\n" if period_tag else ""
    if period_tag:
        head = f"""SELECT
{select_tag}  '{biz}' AS biz,
  CAST(0 AS BIGINT) AS show_pv,
  CAST(0 AS BIGINT) AS click_pv,
  CAST(SUM(COALESCE(o.pay_amt, 0)) AS DOUBLE) AS gmv,
  CAST(SUM(COALESCE(o.sku_num, 0)) AS BIGINT) AS ord_sku_num,
  CAST(0 AS BIGINT) AS show_uv,
  COUNT(DISTINCT o.mid) AS buyer_cnt
"""
        group_by = "GROUP BY 1, 2"
        date_col = ""
    else:
        head = f"""SELECT
  '{biz}' AS biz,
  o.log_date,
  CAST(0 AS BIGINT) AS show_pv,
  CAST(0 AS BIGINT) AS click_pv,
  CAST(SUM(COALESCE(o.pay_amt, 0)) AS DOUBLE) AS gmv,
  CAST(SUM(COALESCE(o.sku_num, 0)) AS BIGINT) AS ord_sku_num,
  CAST(0 AS BIGINT) AS order_cnt,
  CAST(0 AS BIGINT) AS show_uv,
  COUNT(DISTINCT o.mid) AS buyer_cnt
"""
        group_by = "GROUP BY 1, 2"
        date_col = ""
    return f"""
{head}FROM bi_mall.dwd_ichiban_sub_ord_a_d o
INNER JOIN bi_mall.dim_ichiban_iteminfo p
  ON CAST(o.item_id AS BIGINT) = CAST(p.item_id AS BIGINT)
 AND p.log_date = '{dim}'
WHERE o.log_date BETWEEN '{start}' AND '{end}'
  AND p.sale_type_name = '{biz}'
  {cate}{spu}
{group_by}
""".strip()


def minghe_trend_sql(biz: str, start: str, end: str, dim: str, cates, spus=None) -> str:
    return build_minghe_order_sql(biz, start, end, dim, cates, spus, period_tag=None)


def minghe_period_sql(
    biz: str, start: str, end: str, dim: str, tag: str, cates, spus=None
) -> str:
    return build_minghe_order_sql(biz, start, end, dim, cates, spus, period_tag=tag)


def minghe_supply_sql(dim: str, cates) -> str:
    """在架供给 + 一番赏烂箱 / 磁力赏残箱（箱级汇总到业态）。

    烂箱：一番赏且存在 A 赏抽空的在架箱。
    残箱：磁力赏且头赏剩余/箱总剩余 < 15%（头赏=sub_item_type=1）。
    """
    cate = ichiban_cate_clause(cates, "p")
    return f"""
WITH parent AS (
  SELECT
    CAST(item_id AS BIGINT) AS item_id,
    item_name,
    sale_type_name,
    ichiban_cate_name,
    CAST(status AS BIGINT) AS spu_status
  FROM bi_mall.dim_ichiban_iteminfo
  WHERE log_date = '{dim}'
),
sub AS (
  SELECT
    CAST(item_id AS BIGINT) AS item_id,
    CAST(sub_sku_id AS BIGINT) AS sub_sku_id,
    group_name,
    CAST(sub_item_type AS BIGINT) AS sub_item_type
  FROM bi_mall.dim_ichiban_sub_iteminfo
  WHERE log_date = '{dim}'
),
stock AS (
  SELECT
    CAST(sale_item_id AS BIGINT) AS item_id,
    CAST(box_id AS BIGINT) AS box_id,
    CAST(sub_sku_id AS BIGINT) AS sub_sku_id,
    CAST(stock AS BIGINT) AS stock,
    CAST(is_sold_out AS BIGINT) AS is_sold_out
  FROM bi_mall.dwd_ichiban_sub_sku_stock_a_d
  WHERE log_date = '{dim}'
),
box_agg AS (
  SELECT
    s.item_id,
    MAX(p.sale_type_name) AS biz,
    s.box_id,
    SUM(s.stock) AS box_stock,
    SUM(CASE WHEN sub.group_name = 'A赏' THEN s.stock ELSE 0 END) AS a_stock,
    SUM(CASE WHEN sub.group_name = 'A赏' THEN 1 ELSE 0 END) AS a_rows,
    SUM(CASE WHEN sub.sub_item_type = 1 THEN s.stock ELSE 0 END) AS head_stock
  FROM stock s
  JOIN parent p ON s.item_id = p.item_id
  LEFT JOIN sub
    ON sub.item_id = s.item_id AND sub.sub_sku_id = s.sub_sku_id
  WHERE s.is_sold_out <> 1
    AND p.spu_status = 1
    AND p.sale_type_name IN ('一番赏', '磁力赏')
    {cate}
  GROUP BY s.item_id, s.box_id
),
flagged AS (
  SELECT
    item_id,
    biz,
    box_id,
    box_stock,
    CASE WHEN biz = '一番赏' AND a_rows > 0 AND a_stock = 0 THEN 1 ELSE 0 END AS is_lanxiang,
    CASE WHEN biz = '磁力赏' AND box_stock > 0
          AND CAST(head_stock AS DOUBLE) / CAST(box_stock AS DOUBLE) < 0.15
         THEN 1 ELSE 0 END AS is_canxiang
  FROM box_agg
)
SELECT
  biz,
  COUNT(DISTINCT item_id) AS online_spu_cnt,
  COUNT(DISTINCT box_id) AS online_box_cnt,
  CAST(SUM(box_stock) AS BIGINT) AS total_stock,
  COUNT(DISTINCT CASE WHEN is_lanxiang = 1 THEN item_id END) AS lanxiang_spu_cnt,
  COUNT(DISTINCT CASE WHEN is_canxiang = 1 THEN item_id END) AS canxiang_spu_cnt,
  COUNT(DISTINCT CASE WHEN is_lanxiang = 1 THEN box_id END) AS lanxiang_box_cnt,
  COUNT(DISTINCT CASE WHEN is_canxiang = 1 THEN box_id END) AS canxiang_box_cnt
FROM flagged
GROUP BY 1
""".strip()


def safe_query(label: str, sql: str, cfg: dict, timeout: int = 600):
    """单条查询软失败：无权限/失败时返回空行 + 错误信息，不中断整次取数。"""
    try:
        print(f">> {label}...", flush=True)
        resp = run_sql(sql, cfg, timeout=timeout)
        if resp.get("code") != 200:
            msg = str(resp.get("msg") or resp)[:400]
            print(f"!! {label} failed: {msg}", flush=True)
            return [], msg
        return result_rows(resp), ""
    except Exception as e:
        print(f"!! {label} exception: {e}", flush=True)
        return [], str(e)[:400]

def result_rows(resp: dict):
    if resp.get("code") != 200:
        raise RuntimeError(str(resp.get("msg") or resp)[:300])
    return (resp.get("data") or {}).get("result") or []


def fetch_board(payload: dict) -> dict:
    cfg = load_config()
    t0 = payload.get("trendStart") or ""
    t1 = payload.get("trendEnd") or ""
    m0 = payload.get("mainStart") or ""
    m1 = payload.get("mainEnd") or ""
    c0 = payload.get("cmpStart") or ""
    c1 = payload.get("cmpEnd") or ""
    dim_iso = payload.get("dimDate") or t1 or m1
    cates = payload.get("cates") or []
    spus_raw = payload.get("spus") or ""
    spus = [x for x in spus_raw.replace("，", ",").replace("\n", ",").split(",") if x.strip()]
    spus = [s.strip() for s in spus]
    include_minghe = payload.get("includeMinghe", True)

    if not t0 or not t1:
        raise ValueError("请填写趋势起止日期（或先点「填 56 天趋势窗」）")
    if not dim_iso:
        raise ValueError("请填写属性维分区日")

    ts, te = to_log(t0), to_log(t1)
    need_cate = bool(cates)
    warnings = []
    print(">> resolve dim date...", flush=True)
    try:
        dim, dim_warn = resolve_dim_date(cfg, dim_iso, need_cate)
        if dim_warn:
            warnings.append(dim_warn)
    except Exception as e:
        # 属性维探测失败时仍用用户填写日（明盒不依赖该维）
        dim = to_log(dim_iso)
        warnings.append(f"属性维探测失败，沿用 {dim}：{e}")

    out = {
        "trend": [],
        "main": [],
        "cmp": [],
        "minghe_trend": [],
        "minghe_main": [],
        "minghe_cmp": [],
        "minghe_supply": [],
        "meta": {
            "trend": [ts, te],
            "dim_requested": to_log(dim_iso),
            "dim": dim,
            "cates": cates,
            "warning": "",
            "minghe_warning": "",
        },
    }

    # 1) 魔力赏 / 惊喜赏 trend（软失败，便于仅看明盒）
    sql_trend = (
        trend_sql("魔力赏", ts, te, dim, cates, spus)
        + "\nUNION ALL\n"
        + trend_sql("惊喜赏", ts, te, dim, cates, spus)
        + "\nORDER BY 1, 2"
    )
    rows, err = safe_query("trend 魔力赏/惊喜赏", sql_trend, cfg, timeout=600)
    out["trend"] = rows
    if err:
        warnings.append("魔力赏/惊喜赏趋势：" + err)

    # 2) main
    if m0 and m1:
        sql_main = (
            period_sql("魔力赏", to_log(m0), to_log(m1), dim, "main", cates, spus)
            + "\nUNION ALL\n"
            + period_sql("惊喜赏", to_log(m0), to_log(m1), dim, "main", cates, spus)
        )
        rows, err = safe_query("main 魔力赏/惊喜赏", sql_main, cfg, timeout=300)
        out["main"] = rows
        if err:
            warnings.append("魔力赏/惊喜赏主区间：" + err)

    # 3) cmp
    if c0 and c1:
        sql_cmp = (
            period_sql("魔力赏", to_log(c0), to_log(c1), dim, "cmp", cates, spus)
            + "\nUNION ALL\n"
            + period_sql("惊喜赏", to_log(c0), to_log(c1), dim, "cmp", cates, spus)
        )
        rows, err = safe_query("cmp 魔力赏/惊喜赏", sql_cmp, cfg, timeout=300)
        out["cmp"] = rows
        if err:
            warnings.append("魔力赏/惊喜赏对比区间：" + err)

    # 4) 一番赏 / 磁力赏（明盒）
    minghe_warns = []
    if include_minghe:
        # 明盒属性维用用户 dim；若维表无分区可回退昨天起 14 天探测 dim_ichiban_iteminfo
        minghe_dim = dim
        try:
            d0 = parse_log_date(dim)
            for i in range(0, 14):
                d = d0 - timedelta(days=i)
                logd = d.strftime("%Y%m%d")
                probe, _ = safe_query(
                    f"probe ichiban dim {logd}",
                    f"SELECT COUNT(1) c FROM bi_mall.dim_ichiban_iteminfo WHERE log_date='{logd}'",
                    cfg,
                    timeout=120,
                )
                if probe and int(probe[0].get("c") or 0) > 0:
                    if i > 0:
                        minghe_warns.append(f"明盒维表 {dim} 无数据，已改用 {logd}")
                    minghe_dim = logd
                    break
        except Exception as e:
            minghe_warns.append(f"明盒维表探测异常：{e}")

        sql_mt = (
            minghe_trend_sql("一番赏", ts, te, minghe_dim, cates, spus)
            + "\nUNION ALL\n"
            + minghe_trend_sql("磁力赏", ts, te, minghe_dim, cates, spus)
            + "\nORDER BY 1, 2"
        )
        rows, err = safe_query("trend 一番赏/磁力赏", sql_mt, cfg, timeout=600)
        out["minghe_trend"] = rows
        if err:
            minghe_warns.append("订单趋势：" + err)

        if m0 and m1:
            sql_mm = (
                minghe_period_sql("一番赏", to_log(m0), to_log(m1), minghe_dim, "main", cates, spus)
                + "\nUNION ALL\n"
                + minghe_period_sql("磁力赏", to_log(m0), to_log(m1), minghe_dim, "main", cates, spus)
            )
            rows, err = safe_query("main 一番赏/磁力赏", sql_mm, cfg, timeout=300)
            out["minghe_main"] = rows
            if err:
                minghe_warns.append("订单主区间：" + err)

        if c0 and c1:
            sql_mc = (
                minghe_period_sql("一番赏", to_log(c0), to_log(c1), minghe_dim, "cmp", cates, spus)
                + "\nUNION ALL\n"
                + minghe_period_sql("磁力赏", to_log(c0), to_log(c1), minghe_dim, "cmp", cates, spus)
            )
            rows, err = safe_query("cmp 一番赏/磁力赏", sql_mc, cfg, timeout=300)
            out["minghe_cmp"] = rows
            if err:
                minghe_warns.append("订单对比区间：" + err)

        rows, err = safe_query(
            "supply 烂箱残箱", minghe_supply_sql(minghe_dim, cates), cfg, timeout=600
        )
        out["minghe_supply"] = rows
        if err:
            minghe_warns.append("供给/烂箱残箱：" + err)

        out["meta"]["minghe_dim"] = minghe_dim

    out["meta"]["warning"] = "; ".join(warnings)
    out["meta"]["minghe_warning"] = "; ".join(minghe_warns)

    has_blind = bool(out["trend"] or out["main"])
    has_minghe = bool(out["minghe_trend"] or out["minghe_main"] or out["minghe_supply"])
    if not has_blind and not has_minghe:
        raise RuntimeError(
            "查询无有效结果。"
            f" dim实际={dim}；类目={cates or '全部'}。"
            + (f" 魔力赏/惊喜赏：{out['meta']['warning']}" if out["meta"]["warning"] else "")
            + (f" 明盒：{out['meta']['minghe_warning']}" if out["meta"]["minghe_warning"] else "")
            + " 若提示无表权限，请到数据地图申请后重试。"
        )

    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIR), **kwargs)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _json(self, code: int, obj: dict):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self.path = "/" + HTML_NAME
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/board":
            self._json(404, {"ok": False, "error": "not found"})
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n).decode("utf-8") if n else "{}"
            payload = json.loads(body or "{}")
            print("API /api/board", payload, flush=True)
            data = fetch_board(payload)
            self._json(200, {"ok": True, "data": data})
        except Exception as e:
            traceback.print_exc()
            self._json(500, {"ok": False, "error": str(e)})


def main():
    if not (DIR / HTML_NAME).exists():
        print("缺少 HTML:", DIR / HTML_NAME)
        sys.exit(1)

    cfg_label = "未配置（仅预览页面，一键取数不可用）"
    try:
        cfg = load_config()
        cfg_label = cfg.get("_source") or str(resolve_config_path())
    except Exception as e:
        print("配置未就绪，先以预览模式启动:", e, flush=True)

    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print("=" * 56)
    print("赏类看板本地服务已启动")
    print("本机打开:", f"http://127.0.0.1:{PORT}/")
    if HOST in ("0.0.0.0", "::"):
        print("局域网同事可访问: http://<你的内网IP>:%s/" % PORT)
        print("（取数走你本机 Token，请仅在可信内网使用）")
    else:
        print("仅本机可访问。若要给同网同事用，请用 启动看板-局域网.sh / .bat")
    print("配置:", cfg_label)
    print("Ctrl+C 结束")
    print("=" * 56)
    try:
        import webbrowser

        webbrowser.open(f"http://127.0.0.1:{PORT}/")
    except Exception:
        pass
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
