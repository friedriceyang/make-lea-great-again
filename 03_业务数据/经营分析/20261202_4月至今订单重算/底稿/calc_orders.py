# -*- coding: utf-8 -*-
# 05杨炒锅：后台实取口径重算（2026-04-01 至今，JW军网 + JD京东，订单级）
import json, io, sys, csv, os
from collections import defaultdict, Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(BASE)

def load(src):
    return json.load(open(os.path.join(BASE, f"{src}_raw.json"), encoding="utf-8"))

jw, jd = load("jw"), load("jd")
for r in jw: r["source"] = "JW军网"
for r in jd: r["source"] = "JD京东"
allrows = jw + jd

def f(x):
    try: return float(x or 0)
    except Exception: return 0.0

# 状态归类（11月已核实字典；80 未在字典，单列待核）
def bucket(state):
    s = str(state)
    if s == "50": return "完成"
    if s == "-10": return "已取消"
    return "在途/待处理"

# 全期总览
def agg(rows):
    n = len(rows)
    amt = round(sum(f(r["amt"]) for r in rows), 2)
    return {"单量": n, "金额_元": amt, "金额_万": round(amt/10000, 2)}

overview = {"区间": "2026-04-01 ~ 2026-12-02", "后台实取口径": agg(allrows)}
overview["分来源"] = {
    "JW军网": agg(jw),
    "JD京东": agg(jd),
}
# 状态归类
by_bucket = defaultdict(list)
for r in allrows:
    by_bucket[bucket(r.get("state"))].append(r)
overview["按状态归类"] = {k: agg(v) for k, v in by_bucket.items()}
# 取消明细（JW -10）
cancel = [r for r in allrows if str(r.get("state")) == "-10"]
overview["已取消明细"] = {"单量": len(cancel), "金额_元": round(sum(f(r["amt"]) for r in cancel), 2)}

# 分月
months = sorted({r["t"][:7] for r in allrows})
by_month = []
for m in months:
    mr = [r for r in allrows if r["t"][:7] == m]
    jwm = [r for r in mr if r["source"] == "JW军网"]
    jdm = [r for r in mr if r["source"] == "JD京东"]
    row = {"月份": m, **agg(mr), "JW": agg(jwm), "JD": agg(jdm)}
    # 分状态
    sb = defaultdict(float); sn = defaultdict(int)
    for r in mr:
        sb[bucket(r.get("state"))] += f(r["amt"]); sn[bucket(r.get("state"))] += 1
    row["完成_单量"] = sn["完成"]; row["完成_金额_万"] = round(sb["完成"]/10000, 2)
    row["在途_单量"] = sn["在途/待处理"]; row["在途_金额_万"] = round(sb["在途/待处理"]/10000, 2)
    row["取消_单量"] = sn["已取消"]; row["取消_金额_万"] = round(sb["已取消"]/10000, 2)
    by_month.append(row)

# 分来源 x 月
by_src_month = []
for m in months:
    for src, lst in (("JW军网", jw), ("JD京东", jd)):
        mr = [r for r in lst if r["t"][:7] == m]
        if mr: by_src_month.append({"月份": m, "来源": src, **agg(mr)})

# 状态码分布原始
state_dist = Counter(str(r.get("state")) for r in allrows)
overview["状态码分布"] = dict(state_dist)

result = {
    "口径说明": "G采通后台实取，salespersonId=110 杨帆，订单级；下单时间归月；JD UTC 已转+8；与台账（业务日期/全渠道/红冲分列）不可直接相减",
    "总览": overview,
    "分月": by_month,
    "分来源分月": by_src_month,
}

json.dump(result, open(os.path.join(BASE, "重算聚合.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 明细 CSV
with open(os.path.join(BASE, "后台订单明细_20260401至今.csv"), "w", encoding="utf-8-sig", newline="") as fp:
    w = csv.writer(fp)
    w.writerow(["来源", "订单编号", "下单时间", "金额", "项目名称", "对接平台/店铺", "状态码", "状态归类"])
    for r in sorted(allrows, key=lambda x: x["t"]):
        w.writerow([r["source"], r["code"], r["t"], f(r["amt"]), r.get("proj",""), r.get("plat") or r.get("shop") or "", r.get("state"), bucket(r.get("state"))])

# 打印总览与分月
print(json.dumps(overview, ensure_ascii=False, indent=2))
print("\n分月：")
for row in by_month:
    print(f"  {row['月份']}: {row['单量']}单 {row['金额_万']}万 | JW {row['JW']['单量']}/{row['JW']['金额_万']}万 | JD {row['JD']['单量']}/{row['JD']['金额_万']}万 | 完成{row['完成_单量']}/{row['完成_金额_万']}万 在途{row['在途_单量']}/{row['在途_金额_万']}万 取消{row['取消_单量']}/{row['取消_金额_万']}万")
