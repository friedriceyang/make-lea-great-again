#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""06杨炒勺 独立复算基准（标准库，无 pandas 依赖）。

输入（只读）：
  - 杨帆_FY26_订单筛选明细.csv  FY26 台帐，销售员=杨帆，2026-04-01~11-28
  - 本地_202611_杨帆明细.csv    11 月本地逐笔核对稿
口径冻结（本轮不改）：
  - 时间窗：FY26 2026-04-01~2026-11-28；11 月 2026-11-01~2026-11-28（未满月，缺 11-29/30）
  - 金额口径：成交额（订单金额，元）；正向 amt>=0，红冲 amt<0，净额=正向+红冲
  - 去重键：客户编码 + 订单编号 + 业务日期（订单编号非唯一键，见 DQ-06）
  - 客户归并：按客户编码归并，母子公司不另行合并
输出：baseline_recompute.json（机械汇总，不含业务判断）
"""
from __future__ import annotations

import csv
import json
import os
import re
import statistics
from collections import defaultdict
from datetime import date

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
FY26 = os.path.join(BASE, "杨帆_FY26_订单筛选明细.csv")
NOV = os.path.join(BASE, "本地_202611_杨帆明细.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "baseline_recompute.json")

NUM = re.compile(r"-?\d+(?:\.\d+)?")


def parse_amt(x):
    if x is None:
        return None
    s = str(x).replace(",", "").replace("，", "").strip()
    if not s:
        return None
    m = NUM.search(s)
    return float(m.group()) if m else None


def parse_date(x):
    s = str(x).strip()
    if not s:
        return None
    try:
        y, mo, d = s[:10].split("-")
        return date(int(y), int(mo), int(d))
    except Exception:
        return None


def load(path):
    rows = []
    enc = "utf-8-sig"
    with open(path, "r", encoding=enc, newline="") as f:
        r = csv.DictReader(f)
        for d in r:
            d = {k: (v or "").strip() for k, v in d.items()}
            amt = parse_amt(d.get("金额(元)"))
            dt = parse_date(d.get("业务日期"))
            if amt is None or dt is None:
                continue
            d["_amt"] = amt
            d["_date"] = dt
            rows.append(d)
    return rows


def agg(rows):
    fwd = [x for x in rows if x["_amt"] >= 0]
    red = [x for x in rows if x["_amt"] < 0]
    fwd_sum = round(sum(x["_amt"] for x in fwd), 2)
    red_sum = round(sum(x["_amt"] for x in red), 2)
    cust_fwd = {x["客户编码"] for x in fwd}
    cust_all = {x["客户编码"] for x in rows}
    amts = [x["_amt"] for x in fwd]
    return {
        "行数": len(rows),
        "正向笔数": len(fwd),
        "正向金额_元": fwd_sum,
        "正向金额_万": round(fwd_sum / 10000, 2),
        "红冲笔数": len(red),
        "红冲金额_元": red_sum,
        "红冲金额_万": round(red_sum / 10000, 4),
        "净额_元": round(fwd_sum + red_sum, 2),
        "净额_万": round((fwd_sum + red_sum) / 10000, 2),
        "客户数(全部)": len(cust_all),
        "客户数(有正向)": len(cust_fwd),
        "订单均价_元": round(fwd_sum / len(fwd), 2) if fwd else None,
        "客单价_元_按正向户": round(fwd_sum / len(cust_fwd), 2) if cust_fwd else None,
        "客单价_元_按全部户": round(fwd_sum / len(cust_all), 2) if cust_all else None,
        "单笔中位数_元": round(statistics.median(amts), 2) if amts else None,
        "单笔最大_元": round(max(amts), 2) if amts else None,
        "单笔最小_元": round(min(amts), 2) if amts else None,
        "千元以下笔数": sum(1 for a in amts if a < 1000),
        "千元以下占比%": round(sum(1 for a in amts if a < 1000) / len(amts) * 100, 1) if amts else None,
        "万元以上笔数": sum(1 for a in amts if a >= 10000),
        "万元以上金额_元": round(sum(a for a in amts if a >= 10000), 2),
        "万元以上金额_万": round(sum(a for a in amts if a >= 10000) / 10000, 2),
    }


def by_month(rows):
    m = defaultdict(list)
    for x in rows:
        m[f"{x['_date']:%Y-%m}"].append(x)
    out = {}
    for k in sorted(m):
        out[k] = agg(m[k])
    return out


def customer_map(rows):
    """客户编码 -> {名称, 正向金额, 正向笔数, 红冲金额, 日期集合, 品类集, 渠道集}"""
    c = defaultdict(lambda: {"名称": "", "正向金额": 0.0, "正向笔数": 0, "红冲金额": 0.0,
                             "红冲笔数": 0, "日期": set(), "品类": set(), "渠道": set()})
    for x in rows:
        k = x["客户编码"]
        e = c[k]
        e["名称"] = x["客户名称"]
        e["日期"].add(x["_date"])
        if x.get("产品二级"):
            e["品类"].add(x["产品二级"])
        if x.get("单据来源"):
            e["渠道"].add(x["单据来源"])
        if x["_amt"] >= 0:
            e["正向金额"] += x["_amt"]
            e["正向笔数"] += 1
        else:
            e["红冲金额"] += x["_amt"]
            e["红冲笔数"] += 1
    for e in c.values():
        e["正向金额"] = round(e["正向金额"], 2)
        e["红冲金额"] = round(e["红冲金额"], 2)
    return c


def cat_agg(rows, field):
    d = defaultdict(lambda: {"金额": 0.0, "笔数": 0})
    for x in rows:
        if x["_amt"] >= 0:
            d[x[field] or "（空）"]["金额"] += x["_amt"]
            d[x[field] or "（空）"]["笔数"] += 1
    return {k: {"金额_元": round(v["金额"], 2), "金额_万": round(v["金额"] / 10000, 2),
                "笔数": v["笔数"]} for k, v in sorted(d.items(), key=lambda kv: -kv[1]["金额"])}


def main():
    fy = load(FY26)
    nov_local = load(NOV)

    sales = sorted({x["销售员"] for x in fy})
    marks = sorted({x["口径标记"] for x in fy})
    date_min = min(x["_date"] for x in fy)
    date_max = max(x["_date"] for x in fy)

    nov = [x for x in fy if x["_date"] >= date(2026, 11, 1) and x["_date"] <= date(2026, 11, 28)]
    oct_ = [x for x in fy if x["_date"] >= date(2026, 10, 1) and x["_date"] <= date(2026, 10, 31)]

    nov_c = customer_map(nov)
    oct_c = customer_map(oct_)
    fy_c = customer_map(fy)

    nov_codes = {k for k, v in nov_c.items() if v["正向笔数"] > 0}
    oct_codes = {k for k, v in oct_c.items() if v["正向笔数"] > 0}
    retained = nov_codes & oct_codes
    returned = nov_codes - oct_codes          # 10月无正向、11月有
    churned = oct_codes - nov_codes           # 10月有、11月无
    # 新客：FY26 窗口内首单落在 11 月
    first_month = {}
    for k, v in fy_c.items():
        if v["日期"]:
            first_month[k] = min(v["日期"])
    new_in_nov = {k for k in returned if first_month.get(k) and first_month[k] >= date(2026, 11, 1)}
    # 回流：11 月有、10 月无、但 FY26 窗口内 10 月之前出现过
    returned_ever = {k for k in returned if k in fy_c and first_month.get(k) and first_month[k] < date(2026, 11, 1)}

    def cust_amt(cm, code):
        return cm[code]["正向金额"] if code in cm else 0.0

    # 客户级桥接（正向口径，元）
    bridge = {"回流客户": [], "存量加量": [], "存量缩减": [], "流失带走": [], "新客": []}
    ret_add = ret_drop = churn_amt = new_amt = 0.0
    for k in sorted(retained):
        n, o = cust_amt(nov_c, k), cust_amt(oct_c, k)
        diff = round(n - o, 2)
        row = {"客户编码": k, "名称": nov_c[k]["名称"], "11月_元": n, "10月_元": o, "差额_元": diff}
        if diff >= 0:
            bridge["存量加量"].append(row)
            ret_add += diff
        else:
            bridge["存量缩减"].append(row)
            ret_drop += diff
    for k in sorted(returned):
        n = cust_amt(nov_c, k)
        row = {"客户编码": k, "名称": nov_c[k]["名称"], "11月_元": n, "10月_元": 0.0, "差额_元": n,
               "类型": "新客" if k in new_in_nov else "回流(10月前出现过)"}
        if k in new_in_nov:
            bridge["新客"].append(row)
            new_amt += n
        else:
            bridge["回流客户"].append(row)
            ret_add += n
    for k in sorted(churned):
        o = cust_amt(oct_c, k)
        bridge["流失带走"].append({"客户编码": k, "名称": oct_c[k]["名称"], "11月_元": 0.0, "10月_元": o, "差额_元": -o})
        churn_amt += o

    # 集中度
    ranked = sorted(nov_c.items(), key=lambda kv: -kv[1]["正向金额"])
    total = sum(v["正向金额"] for _, v in ranked)
    cr = {f"CR{k}": round(sum(v["正向金额"] for _, v in ranked[:k]) / total * 100, 2) for k in (1, 3, 5, 10)}

    # 周节奏（ISO 周）
    weekly = defaultdict(lambda: {"笔数": 0, "金额": 0.0})
    for x in nov:
        if x["_amt"] >= 0:
            iso = x["_date"].isocalendar()
            wk = f"{iso[0]}-W{iso[1]:02d}"
            weekly[wk]["笔数"] += 1
            weekly[wk]["金额"] += x["_amt"]
    daily = defaultdict(lambda: {"笔数": 0, "金额": 0.0})
    for x in nov:
        if x["_amt"] >= 0:
            daily[x["_date"].isoformat()]["笔数"] += 1
            daily[x["_date"].isoformat()]["金额"] += x["_amt"]

    # 大额单（>=1万）逐笔
    big = [{"客户名称": x["客户名称"], "业务日期": x["_date"].isoformat(), "订单编号": x["订单编号"],
            "产品一级": x["产品一级"], "产品二级": x["产品二级"], "单据来源": x["单据来源"],
            "金额_元": x["_amt"]} for x in nov if x["_amt"] >= 10000]
    big.sort(key=lambda r: -r["金额_元"])

    res = {
        "meta": {
            "脚本": "scripts/recompute_nov.py（06杨炒勺独立复算，标准库）",
            "FY26文件": os.path.basename(FY26),
            "本地11月文件": os.path.basename(NOV),
            "销售员取值": sales,
            "口径标记取值": marks,
            "日期范围": [date_min.isoformat(), date_max.isoformat()],
            "FY26行数": len(fy),
            "11月本地明细行数": len(nov_local),
            "金额口径": "成交额(元)；正向>=0 / 红冲<0 / 净额=正向+红冲",
            "去重键": "客户编码+订单编号+业务日期",
            "客户归并": "按客户编码，母子公司不另行合并",
        },
        "月度": by_month(fy),
        "11月汇总": agg(nov),
        "10月汇总": agg(oct_),
        "11月品类_产品二级": cat_agg(nov, "产品二级"),
        "11月渠道_单据来源": cat_agg(nov, "单据来源"),
        "11月产品一级": cat_agg(nov, "产品一级"),
        "集中度": cr,
        "客户流动": {
            "11月有正向户数": len(nov_codes),
            "10月有正向户数": len(oct_codes),
            "两月都有(留存)": len(retained),
            "10月无11月有": len(returned),
            "其中新客(FY26首单在11月)": len(new_in_nov),
            "其中回流(10月前出现过)": len(returned_ever),
            "10月有11月无": len(churned),
            "新客编码": sorted(new_in_nov),
            "回流编码": sorted(returned_ever),
            "流失编码": sorted(churned),
        },
        "桥接_增量分解_元": {
            "11月正向_元": round(sum(v["正向金额"] for v in nov_c.values()), 2),
            "10月正向_元": round(sum(v["正向金额"] for v in oct_c.values()), 2),
            "增量_元": round(sum(v["正向金额"] for v in nov_c.values()) - sum(v["正向金额"] for v in oct_c.values()), 2),
            "回流客户贡献_元": round(sum(r["11月_元"] for r in bridge["回流客户"]), 2),
            "新客贡献_元": round(new_amt, 2),
            "存量加量_元": round(sum(r["差额_元"] for r in bridge["存量加量"]), 2),
            "存量缩减_元": round(sum(r["差额_元"] for r in bridge["存量缩减"]), 2),
            "流失带走_元": round(-churn_amt, 2),
            "校验_各项之和_元": round(sum(r["差额_元"] for r in bridge["回流客户"]) + new_amt
                                    + sum(r["差额_元"] for r in bridge["存量加量"])
                                    + sum(r["差额_元"] for r in bridge["存量缩减"])
                                    - churn_amt, 2),
        },
        "桥接明细": bridge,
        "周节奏": {k: {"笔数": v["笔数"], "金额_元": round(v["金额"], 2), "金额_万": round(v["金额"] / 10000, 2)}
                   for k, v in sorted(weekly.items())},
        "日节奏": {k: {"笔数": v["笔数"], "金额_元": round(v["金额"], 2), "金额_万": round(v["金额"] / 10000, 2)}
                   for k, v in sorted(daily.items())},
        "大额单_万元以上": big,
        "TOP10客户": [{"客户编码": k, "名称": v["名称"], "金额_元": round(v["正向金额"], 2),
                      "金额_万": round(v["正向金额"] / 10000, 2), "笔数": v["正向笔数"],
                      "品类": sorted(v["品类"])} for k, v in ranked[:10]],
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)

    # 控制台摘要
    s11, s10 = res["11月汇总"], res["10月汇总"]
    print(f"FY26 行数 {len(fy)}；期间 {date_min} ~ {date_max}；销售员 {sales}；口径标记 {marks}")
    print(f"11月: 正向 {s11['正向笔数']} 笔 / {s11['正向金额_万']} 万；红冲 {s11['红冲笔数']} 笔 {s11['红冲金额_元']}；"
          f"净 {s11['净额_万']} 万；正向户 {s11['客户数(有正向)']} / 全部 {s11['客户数(全部)']}")
    print(f"10月: 正向 {s10['正向笔数']} 笔 / {s10['正向金额_万']} 万；红冲 {s10['红冲笔数']} 笔 {s10['红冲金额_元']}；净 {s10['净额_万']} 万")
    print(f"订单均价 {s11['订单均价_元']}；客单价(正向户) {s11['客单价_元_按正向户']}；客单价(全部户) {s11['客单价_元_按全部户']}")
    print("流动:", res["客户流动"])
    b = res["桥接_增量分解_元"]
    print("桥接:", json.dumps(b, ensure_ascii=False))
    print("集中度:", cr)
    print("大额单笔数:", len(big))
    print("JSON ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
