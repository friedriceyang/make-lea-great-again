# -*- coding: utf-8 -*-
import json, os, sqlite3

zt = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"


def L(p):
    return json.load(open(os.path.join(zt, p), encoding="utf-8"))


ins = L(r"work\20261215\05\inserted_inquiry_20261215.json")
print("05 标讯入库:", type(ins).__name__, len(ins))
if isinstance(ins, dict):
    print(" keys", list(ins)[:8])
dr = L(r"data\delivery_risk_20261215.json")
print("04 风险 keys", list(dr)[:10])
print("  in_transit", dr.get("in_transit"), "top10", len(dr.get("top10") or []))
cg = L(r"data\cust_inq_match_20261215.json")
print("01 匹配 keys", list(cg)[:8] if isinstance(cg, dict) else len(cg))
if isinstance(cg, dict):
    for k in ("groups", "matched", "items"):
        if k in cg:
            print("   ", k, len(cg[k]))
iv = L(r"nightcity\data\innov.json")
print("创新 items", len(iv.get("items", [])), "fetched", iv.get("fetched_at"))
m = L(r"work\20261215\06\metrics_20261215.json")
print("06 metrics keys", list(m)[:12])

con = sqlite3.connect("file:" + os.path.join(zt, "data", "ops.db") + "?mode=ro", uri=True)
q = lambda s: con.execute(s).fetchall()
print("标讯 v37_inquiry:", q("select count(*) from v37_inquiry"))
print("客户:", q("select count(*) from customers"))
print("行动卡:", q("select count(*) from action_cards"))
print("alerts:", q("select count(*) from alerts"))
print("12月状态分布:", q("select status,count(*),round(sum(amount),2) from v37_orders where period='2026-12' group by status order by 2 desc limit 8"))
print("12月 channel_cat 空占比:", q("select sum(case when channel_cat='' or channel_cat is null then 1 else 0 end), count(*) from v37_orders where period='2026-12'"))
con.close()