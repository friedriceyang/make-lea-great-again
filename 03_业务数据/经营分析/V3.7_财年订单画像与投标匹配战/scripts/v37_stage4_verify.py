# -*- coding: utf-8 -*-
"""V3.7 终验复算：库内 v37 表与快照交叉核对，输出验收口径。"""
import json, os, sqlite3, collections, sys

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
SNAP = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row

def q(sql): return con.execute(sql).fetchall()

jd_lines = q("SELECT * FROM v37_orders WHERE source='JD京东'")
jw = q("SELECT * FROM v37_orders WHERE source='JW军网'")
jd_codes = {r["order_code"] for r in jd_lines}
jd_amt = {}
for r in jd_lines: jd_amt.setdefault(r["order_code"], r["amount"])
jw_codes = {r["order_code"] for r in jw}
jw_amt = {}
for r in jw: jw_amt.setdefault(r["order_code"], r["amount"])

prof = q("SELECT * FROM v37_cust_profile")
inq = q("SELECT * FROM v37_inquiry")
match = q("SELECT * FROM v37_match")

long = [r for r in inq if r["days_left"] is not None and r["days_left"] > 5]
paper = [r for r in inq if r["paper_flag"] == 1]

print("=== 库内复算 ===")
print("JD 商品行", len(jd_lines), " JD 去重订单", len(jd_codes), " JD 订单金额", round(sum(jd_amt.values()), 2))
print("JW 去重订单", len(jw_codes), " JW 订单金额", round(sum(jw_amt.values()), 2))
print("客户画像", len(prof), " 询比单", len(inq), " 匹配记录", len(match))
print(">5天项目", len(long), " 纸品项目", len(paper))

# 画像金额合计（归户部分）
prof_amt = round(sum(r["fy_order_amt"] for r in prof), 2)
print("画像客户 JD 金额合计", prof_amt)
paper_rows = sum(r["paper_rows"] for r in prof)
copy_rows = sum(r["copy_rows"] for r in prof)
print("画像纸品行", paper_rows, " 复印行", copy_rows)

# 快照交叉核对
d = json.load(open(SNAP, encoding="utf-8"))
print("\n=== 快照交叉核对 ===")
print("快照 profile", len(d["v37_profile"]), " inquiry", len(d["v37_inquiry"]), " match", len(d["v37_match"]))
s = d["v37_summary"]
print("快照 JD", s["jd"], " JW", s["jw"], " paper_rows", s["paper_rows"])
assert len(d["v37_profile"]) == len(prof)
assert len(d["v37_inquiry"]) == len(inq)
assert len(d["v37_match"]) == len(match)
assert abs(s["jd"]["amt"] - round(sum(jd_amt.values()), 2)) < 1
assert abs(s["jw"]["amt"] - round(sum(jw_amt.values()), 2)) < 1
print("\n[OK] 库内与快照一致")

# 策略标签分布
tags = collections.Counter(r["strategy_tag"] for r in prof)
print("\n策略标签分布:", dict(tags))
# 有纸品客户
paper_cust = [r["name"] for r in prof if r["copy_rows"] > 0]
print("已有复印纸采购客户(", len(paper_cust), "):", "、".join(paper_cust))
con.close()
