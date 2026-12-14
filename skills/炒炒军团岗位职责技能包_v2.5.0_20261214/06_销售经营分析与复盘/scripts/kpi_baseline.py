#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立复算基准：从明细表机械汇总，产出可对账的基准数字。

只做汇总，不做业务判断。金额口径必须由 --amount-kind 显式声明，不同口径不混算。

用法：
  python kpi_baseline.py 明细.csv --amount-kind budget --out baseline.json
  python kpi_baseline.py 台账.xlsx --sheet 订单明细 --amount-kind deal --start 2026-01-01 --end 2026-11-30
  python kpi_baseline.py 明细.csv --col customer=采购单位 --col amount=预算金额

输出：stdout 打印 Markdown 汇总；--out 写 JSON；--md 另存 Markdown。
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger_io import (  # noqa: E402
    FIELD_CN, detect_columns, parse_amount, parse_date, read_table,
)

KIND_CN = {
    "budget": "预算金额", "deal": "成交金额", "framework": "框架单价",
    "quote": "报价", "contract": "合同额", "unknown": "口径未定",
}


def pct(a, b):
    return None if not b else round(a / b * 100, 2)


def build(args):
    header, rows = read_table(args.file, args.sheet)
    if not header:
        raise SystemExit("文件为空或表头缺失")

    overrides = dict(c.split("=", 1) for c in (args.col or []))
    col = detect_columns(header, overrides)

    quality = {
        "总行数": len(rows),
        "金额解析失败": 0,
        "金额多值(只取首个)": 0,
        "日期解析失败": 0,
        "客户字段为空": 0,
        "金额为0或空": 0,
        "金额为负": 0,
        "完全重复行": 0,
    }
    seen = Counter()
    for r in rows:
        seen[tuple(r.get(h, "") for h in header)] += 1
    quality["完全重复行"] = sum(v - 1 for v in seen.values() if v > 1)

    recs = []
    for r in rows:
        cust = (r.get(col["customer"], "") if col["customer"] else "").strip()
        if col["customer"] and not cust:
            quality["客户字段为空"] += 1
        amt, unit, multi = parse_amount(r.get(col["amount"], "")) if col["amount"] else (None, "", False)
        if col["amount"]:
            if amt is None:
                quality["金额解析失败"] += 1
            else:
                if multi:
                    quality["金额多值(只取首个)"] += 1
                if amt == 0:
                    quality["金额为0或空"] += 1
                if amt < 0:
                    quality["金额为负"] += 1
        d = parse_date(r.get(col["date"], "")) if col["date"] else None
        if col["date"] and d is None:
            quality["日期解析失败"] += 1
        recs.append({
            "customer": cust or "（未填客户）",
            "amount": amt,
            "date": d,
            "category": (r.get(col["category"], "") or "").strip() if col["category"] else "",
            "channel": (r.get(col["channel"], "") or "").strip() if col["channel"] else "",
            "sku": (r.get(col["sku"], "") or "").strip() if col["sku"] else "",
            "qty": r.get(col["qty"], "") if col["qty"] else "",
            "orderid": (r.get(col["orderid"], "") or "").strip() if col["orderid"] else "",
            "owner": (r.get(col["owner"], "") or "").strip() if col["owner"] else "",
        })

    if args.start:
        s = _dt.date.fromisoformat(args.start)
        recs = [x for x in recs if x["date"] and x["date"] >= s]
    if args.end:
        e = _dt.date.fromisoformat(args.end)
        recs = [x for x in recs if x["date"] and x["date"] <= e]

    asof = _dt.date.fromisoformat(args.asof) if args.asof else max(
        [x["date"] for x in recs if x["date"]], default=_dt.date.today())

    amts = [x["amount"] for x in recs if x["amount"] is not None]
    total = round(sum(amts), 2)
    by_cust = defaultdict(lambda: {"amount": 0.0, "n": 0, "last": None, "cats": set(), "chan": set()})
    by_cat = defaultdict(float)
    by_chan = defaultdict(float)
    by_month = Counter()
    by_year = Counter()
    for x in recs:
        c = by_cust[x["customer"]]
        c["n"] += 1
        if x["amount"] is not None:
            c["amount"] += x["amount"]
        if x["date"]:
            if c["last"] is None or x["date"] > c["last"]:
                c["last"] = x["date"]
            by_month[f"{x['date']:%Y-%m}"] += 1
            by_year[str(x["date"].year)] += 1
        if x["category"]:
            c["cats"].add(x["category"])
            by_cat[x["category"]] += (x["amount"] or 0)
        if x["channel"]:
            c["chan"].add(x["channel"])
            by_chan[x["channel"]] += (x["amount"] or 0)

    ranked = sorted(by_cust.items(), key=lambda kv: kv[1]["amount"], reverse=True)
    cr = {f"CR{k}": pct(sum(v["amount"] for _, v in ranked[:k]), total) for k in (1, 3, 5)}

    # 近 12 个月频次（用于 F 分）
    f_start = asof - _dt.timedelta(days=365)
    for name, v in by_cust.items():
        v["f12"] = sum(1 for x in recs
                       if x["customer"] == name and x["date"] and x["date"] >= f_start)

    mean_amt = total / len(ranked) if ranked else 0
    var = sum((v["amount"] - mean_amt) ** 2 for _, v in ranked) / len(ranked) if ranked else 0
    std = var ** 0.5

    has_date = bool(col["date"])

    def score(name, v):
        if v["amount"] >= mean_amt + std and v["amount"] > 0:
            m = 3
        elif v["amount"] >= mean_amt:
            m = 2
        elif v["amount"] > 0:
            m = 1
        else:
            m = 0
        if not has_date:
            # 无日期列：R/F 维度不可算，分层降级为仅金额档，必须标注
            layer = "A" if m == 3 else "B" if m == 2 else "C" if m == 1 else "D"
            return {"M": m, "F": None, "R": None, "score": m, "layer": layer,
                    "days_since": None, "degraded": True}
        f = v["f12"]
        f_s = 3 if f >= 6 else 2 if f >= 3 else 1 if f >= 1 else 0
        days = (asof - v["last"]).days if v["last"] else 9999
        r_s = 3 if days <= 90 else 2 if days <= 180 else 1 if days <= 365 else 0
        total_s = m + f_s + r_s
        if (total_s >= 7 and m >= 2) or (m == 3 and r_s >= 1):
            layer = "A"
        elif total_s in (5, 6) and r_s >= 2:
            layer = "B"
        elif total_s in (4, 5) or (m >= 2 and f_s <= 1):
            layer = "C"
        else:
            layer = "D"
        return {"M": m, "F": f_s, "R": r_s, "score": total_s, "layer": layer,
                "days_since": None if days == 9999 else days, "degraded": False}

    customers = []
    for name, v in ranked:
        s = score(name, v)
        customers.append({
            "客户": name, "金额": round(v["amount"], 2), "笔数": v["n"],
            "近12月笔数": v["f12"], "占比%": pct(v["amount"], total),
            "最后日期": v["last"].isoformat() if v["last"] else None,
            "距今天数": s["days_since"], "品类数": len(v["cats"]),
            "M": s["M"], "F": s["F"], "R": s["R"], "总分": s["score"], "分层": s["layer"],
            "分层降级": s["degraded"],
            "备注": "年度集中采购型·低笔数" if v["n"] <= 2 and v["amount"] > mean_amt else "",
        })

    layers = Counter(c["分层"] for c in customers)
    layer_amt = defaultdict(float)
    for c in customers:
        layer_amt[c["分层"]] += c["金额"]

    result = {
        "meta": {
            "文件": os.path.abspath(args.file),
            "工作表": args.sheet,
            "字段映射": {FIELD_CN.get(k, k): v for k, v in col.items() if v},
            "金额口径": KIND_CN[args.amount_kind],
            "统计期间": [args.start, args.end],
            "基准日": asof.isoformat(),
            "记录数(过滤后)": len(recs),
            "生成时间": _dt.datetime.now().isoformat(timespec="seconds"),
        },
        "数据质量": quality,
        "总览": {
            "记录数": len(recs),
            "订单数(按单号去重)": len({x["orderid"] for x in recs if x["orderid"]}) or None,
            "客户数": len(ranked),
            "金额合计": total,
            "金额均值": round(total / len(amts), 2) if amts else None,
            "金额中位数": round(sorted(amts)[len(amts) // 2], 2) if amts else None,
            "金额最大值": round(max(amts), 2) if amts else None,
            "笔均金额": round(total / len(amts), 2) if amts else None,
            "客均金额": round(total / len(ranked), 2) if ranked else None,
        },
        "集中度": cr,
        "分层": {k: {"客户数": layers.get(k, 0), "金额": round(layer_amt[k], 2),
                    "金额占比%": pct(layer_amt[k], total)} for k in ("A", "B", "C", "D")},
        "客户明细": customers,
        "年度记录数": dict(sorted(by_year.items())),
        "月度记录数": dict(sorted(by_month.items())),
        "品类金额Top": dict(sorted(by_cat.items(), key=lambda kv: kv[1], reverse=True)[:args.top]),
        "渠道金额Top": dict(sorted(by_chan.items(), key=lambda kv: kv[1], reverse=True)[:args.top]),
    }
    return result


def render_md(r):
    m, o, q = r["meta"], r["总览"], r["数据质量"]
    L = []
    L.append(f"# 复算基准 · {os.path.basename(m['文件'])}")
    L.append("")
    L.append(f"- 金额口径：**{m['金额口径']}**（不同口径不可相加、不可同比）")
    L.append(f"- 统计期间：{m['统计期间'][0] or '不限'} ~ {m['统计期间'][1] or '不限'}；基准日 {m['基准日']}")
    L.append(f"- 字段映射：" + "；".join(f"{k}={v}" for k, v in m["字段映射"].items()))
    if not m["字段映射"].get("日期"):
        L.append("- **警告：未识别到日期列，R/F 维度不可算，客户分层已降级为仅金额档，禁止直接用于流失判断。**")
    L.append("")
    L.append("## 总览")
    L.append("| 指标 | 数值 |")
    L.append("|---|---|")
    for k, v in o.items():
        if v is not None:
            L.append(f"| {k} | {v:,.2f} |" if isinstance(v, float) else f"| {k} | {v} |")
    L.append("")
    L.append("## 集中度")
    L.append("| " + " | ".join(r["集中度"].keys()) + " |")
    L.append("|" + "---|" * len(r["集中度"]))
    L.append("| " + " | ".join(f"{v}%" if v is not None else "-" for v in r["集中度"].values()) + " |")
    L.append("")
    L.append("## 客户分层（M 金额 / F 近12月频次 / R 活跃度，各 0–3 分）")
    L.append("| 层 | 客户数 | 金额 | 占金额比 |")
    L.append("|---|---|---|---|")
    for k, v in r["分层"].items():
        L.append(f"| {k} | {v['客户数']} | {v['金额']:,.2f} | {v['金额占比%']}% |")
    L.append("")
    L.append(f"## 客户明细（按金额，Top {len(r['客户明细']) if len(r['客户明细'])<15 else 15}）")
    L.append("| 客户 | 金额 | 笔数 | 近12月 | 占比% | 距今天数 | 品类数 | M | F | R | 总 | 层 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    dash = lambda x: "-" if x is None else x  # noqa: E731

    def _f(x):
        return "-" if x is None else f"{x:,.2f}"

    for c in r["客户明细"][:15]:
        L.append(f"| {c['客户'][:28]} | {_f(c['金额'])} | {c['笔数']} | {c['近12月笔数']} | "
                 f"{dash(c['占比%'])} | {dash(c['距今天数'])} | {c['品类数']} | {c['M']} | "
                 f"{dash(c['F'])} | {dash(c['R'])} | "
                 f"{c['总分']} | {c['分层']} |")
    L.append("")
    if r["年度记录数"]:
        L.append("## 年度记录数\n" + "；".join(f"{k}:{v}" for k, v in r["年度记录数"].items()))
        L.append("")
    if r["月度记录数"]:
        L.append("## 月度记录数\n" + "；".join(f"{k}:{v}" for k, v in r["月度记录数"].items()))
        L.append("")
    if r["品类金额Top"]:
        L.append("## 品类金额 Top")
        L.append("| 品类 | 金额 |")
        L.append("|---|---|")
        for k, v in r["品类金额Top"].items():
            L.append(f"| {k[:30]} | {v:,.2f} |")
        L.append("")
    if r["渠道金额Top"]:
        L.append("## 渠道金额 Top\n" + "；".join(f"{k}:{v:,.2f}" for k, v in r["渠道金额Top"].items()))
        L.append("")
    L.append("## 数据质量体检")
    L.append("| 检查项 | 数量 |")
    L.append("|---|---|")
    for k, v in q.items():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append("> 本表为机械汇总，不含判断。金额口径未声明时仅供量级参考，不得写入对外报告。")
    return "\n".join(L)


def main():
    p = argparse.ArgumentParser(description="销售明细独立复算基准")
    p.add_argument("file")
    p.add_argument("--sheet", default=None)
    p.add_argument("--amount-kind", default="unknown",
                   choices=list(KIND_CN.keys()))
    p.add_argument("--asof", default=None, help="基准日 YYYY-MM-DD，默认取数据内最大日期")
    p.add_argument("--start", default=None)
    p.add_argument("--end", default=None)
    p.add_argument("--col", action="append", help="字段覆盖，如 customer=采购单位")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--out", default=None, help="JSON 输出路径")
    p.add_argument("--md", default=None, help="Markdown 输出路径")
    args = p.parse_args()

    r = build(args)
    md = render_md(r)
    print(md)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=2)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(md)


if __name__ == "__main__":
    main()
