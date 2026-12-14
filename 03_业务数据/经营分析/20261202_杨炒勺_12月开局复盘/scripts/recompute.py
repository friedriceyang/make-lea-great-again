# -*- coding: utf-8 -*-
"""06杨炒勺 独立复算基准：从 杨帆_订单明细_20261101-20261202.csv 机械汇总。
只读原始 CSV，不修改。标准库实现，无 pandas 依赖。"""
import csv, json, collections, os, statistics

SRC = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

rows = []
with open(SRC, encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        r["amt"] = round(float(r["订单金额"]), 2)
        r["day"] = r["下单时间"][:10]
        r["month"] = r["day"][:7]
        rows.append(r)

def agg(rs, key=None):
    if key is None:
        return len(rs), round(sum(x["amt"] for x in rs), 2)
    d = collections.defaultdict(list)
    for x in rs:
        d[x[key]].append(x)
    out = {}
    for k, v in d.items():
        out[k] = {"n": len(v), "amt": round(sum(x["amt"] for x in v), 2),
                  "avg": round(sum(x["amt"] for x in v) / len(v), 2)}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["amt"]))

nov = [x for x in rows if x["month"] == "2026-11"]
dec = [x for x in rows if x["month"] == "2026-12"]

res = {}
res["total"] = {"n": len(rows), "amt": round(sum(x["amt"] for x in rows), 2)}
res["nov"] = {"n": len(nov), "amt": round(sum(x["amt"] for x in nov), 2)}
res["dec"] = {"n": len(dec), "amt": round(sum(x["amt"] for x in dec), 2)}

# 渠道
res["nov_by_source"] = agg(nov, "来源")
res["dec_by_source"] = agg(dec, "来源")

# 状态
res["nov_by_status"] = agg(nov, "状态")
res["dec_by_status"] = agg(dec, "状态")
res["nov_source_status"] = {f"{s}·{st}": v for s, g in collections.defaultdict(list, []).items()}
ss = collections.defaultdict(list)
for x in nov:
    ss[f"{x['来源']}·{x['状态']}"].append(x)
res["nov_source_status"] = {k: {"n": len(v), "amt": round(sum(x['amt'] for x in v), 2)} for k, v in
                            sorted(ss.items(), key=lambda kv: -sum(x['amt'] for x in kv[1]))}
ss2 = collections.defaultdict(list)
for x in dec:
    ss2[f"{x['来源']}·{x['状态']}"].append(x)
res["dec_source_status"] = {k: {"n": len(v), "amt": round(sum(x['amt'] for x in v), 2)} for k, v in
                            sorted(ss2.items(), key=lambda kv: -sum(x['amt'] for x in kv[1]))}

# 取消 / 完成 / 剔除取消
canc_nov = [x for x in nov if x["状态"] == "已取消"]
done_nov = [x for x in nov if x["状态"] == "已完成" or (x["来源"] == "JD京东" and x["状态"] == "完成")]
keep_nov = [x for x in nov if x["状态"] != "已取消"]
res["nov_cancelled"] = {"n": len(canc_nov), "amt": round(sum(x["amt"] for x in canc_nov), 2),
                        "orders": [{"id": x["订单编号"], "amt": x["amt"], "服务商": x["服务商账号"], "day": x["day"]} for x in canc_nov]}
res["nov_completed"] = {"n": len(done_nov), "amt": round(sum(x["amt"] for x in done_nov), 2)}
res["nov_excl_cancelled"] = {"n": len(keep_nov), "amt": round(sum(x["amt"] for x in keep_nov), 2)}

# 客户（服务商账号字段）
cust_nov = agg(nov, "服务商账号")
tot_nov_amt = res["nov"]["amt"]
cum = 0
for i, (k, v) in enumerate(cust_nov.items(), 1):
    v["share"] = round(v["amt"] / tot_nov_amt * 100, 2)
    cum += v["amt"]
    v["cum_share"] = round(cum / tot_nov_amt * 100, 2)
res["nov_customers"] = cust_nov
res["nov_customer_count"] = len(cust_nov)
res["nov_cr1"] = round(next(iter(cust_nov.values()))["share"], 2)
res["nov_cr3"] = round(sum(v["amt"] for v in list(cust_nov.values())[:3]) / tot_nov_amt * 100, 2)
res["nov_cr5"] = round(sum(v["amt"] for v in list(cust_nov.values())[:5]) / tot_nov_amt * 100, 2)
res["nov_cr10"] = round(sum(v["amt"] for v in list(cust_nov.values())[:10]) / tot_nov_amt * 100, 2)

# 项目
proj_nov = agg(nov, "项目名称")
for k, v in proj_nov.items():
    v["share"] = round(v["amt"] / tot_nov_amt * 100, 2)
res["nov_projects"] = proj_nov
proj_3c = [x for x in nov if "3C" in x["项目名称"] or "3c" in x["项目名称"]]
res["nov_3c"] = {"n": len(proj_3c), "amt": round(sum(x["amt"] for x in proj_3c), 2),
                 "share": round(sum(x["amt"] for x in proj_3c) / tot_nov_amt * 100, 2)}

# 客单价 / 订单均价
res["nov_avg_order"] = round(tot_nov_amt / res["nov"]["n"], 2)
res["nov_avg_per_customer"] = round(tot_nov_amt / res["nov_customer_count"], 2)

# 按日
def by_day(rs):
    d = collections.defaultdict(list)
    for x in rs:
        d[x["day"]].append(x)
    return {k: {"n": len(v), "amt": round(sum(x["amt"] for x in v), 2)} for k, v in sorted(d.items())}
res["nov_daily"] = by_day(nov)
res["dec_daily"] = by_day(dec)

# 11月同期 11-01~02
nov_early = [x for x in nov if x["day"] in ("2026-11-01", "2026-11-02")]
res["nov_early_1_2"] = {"n": len(nov_early), "amt": round(sum(x["amt"] for x in nov_early), 2),
                        "daily": res["nov_daily"]}

# 12月开局服务商
res["dec_customers"] = agg(dec, "服务商账号")
for k, v in res["dec_customers"].items():
    v["share"] = round(v["amt"] / res["dec"]["amt"] * 100, 2)

# 12月逐单
res["dec_orders"] = [{"id": x["订单编号"], "amt": x["amt"], "source": x["来源"], "proj": x["项目名称"],
                      "cust": x["服务商账号"], "day": x["day"], "time": x["下单时间"], "status": x["状态"]}
                     for x in sorted(dec, key=lambda y: y["下单时间"])]

# 疑似拆单：同来源+同单号+同下单时间
g = collections.defaultdict(list)
for x in nov:
    g[(x["来源"], x["订单编号"], x["下单时间"])].append(x)
dup = {k: v for k, v in g.items() if len(v) > 1}
res["dup_groups_nov"] = [{"key": list(k), "rows": [{"amt": x["amt"], "cust": x["服务商账号"], "proj": x["项目名称"]} for x in v]}
                         for k, v in dup.items()]
res["dup_group_count"] = len(dup)
res["dup_extra_rows"] = sum(len(v) - 1 for v in dup.values())

# 按单号强去重情景（保留每组首行）
seen = set(); dedup = []
for x in nov:
    k = (x["来源"], x["订单编号"])
    if k in seen:
        continue
    seen.add(k); dedup.append(x)
res["nov_dedup_orderid"] = {"n": len(dedup), "amt": round(sum(x["amt"] for x in dedup), 2)}

# 金额分布
res["nov_orders_ge10k"] = {"n": len([x for x in nov if x["amt"] >= 10000]),
                           "amt": round(sum(x["amt"] for x in nov if x["amt"] >= 10000), 2)}
res["nov_orders_lt1k"] = {"n": len([x for x in nov if x["amt"] < 1000])}
res["nov_max_order"] = {"amt": max(x["amt"] for x in nov), "id": max(nov, key=lambda y: y["amt"])["订单编号"],
                        "cust": max(nov, key=lambda y: y["amt"])["服务商账号"]}

# 字段缺失检查
res["dq"] = {
    "amt_parse_fail": 0,
    "date_parse_fail": sum(1 for x in rows if len(x["day"]) != 10),
    "empty_cust": sum(1 for x in rows if not x["服务商账号"].strip()),
    "empty_proj": sum(1 for x in rows if not x["项目名称"].strip()),
    "negative_amt": [x["订单编号"] for x in rows if x["amt"] < 0],
    "zero_amt": sum(1 for x in rows if x["amt"] == 0),
}

with open(os.path.join(OUT, "baseline_recompute.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)

# 打印关键摘要
def w(x): return f"{x/10000:.2f}万"
print("总量:", res["total"])
print("11月:", res["nov"], "| 12月:", res["dec"])
print("11月渠道:", res["nov_by_source"])
print("12月渠道:", res["dec_by_source"])
print("11月状态:", res["nov_by_status"])
print("12月状态:", res["dec_by_status"])
print("11月取消:", res["nov_cancelled"]["n"], w(res["nov_cancelled"]["amt"]))
print("11月完成:", res["nov_completed"])
print("11月剔取消:", res["nov_excl_cancelled"])
print("客户数:", res["nov_customer_count"], "CR1/3/5/10:", res["nov_cr1"], res["nov_cr3"], res["nov_cr5"], res["nov_cr10"])
print("3C:", res["nov_3c"])
print("订单均价/客单价:", res["nov_avg_order"], res["nov_avg_per_customer"])
print("11月1-2日:", res["nov_early_1_2"]["n"], w(res["nov_early_1_2"]["amt"]))
print("12月服务商:", res["dec_customers"])
print("重复组数/多余行:", res["dup_group_count"], res["dup_extra_rows"])
print("单号强去重:", res["nov_dedup_orderid"])
print("11月>=1万:", res["nov_orders_ge10k"], "|<1k:", res["nov_orders_lt1k"])
print("最大单:", res["nov_max_order"])
print("DQ:", res["dq"])
