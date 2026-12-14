# -*- coding: utf-8 -*-
import json, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
jw = json.load(open(f"{BASE}\\jw_raw.json", encoding="utf-8"))
jd = json.load(open(f"{BASE}\\jd_raw.json", encoding="utf-8"))
for r in jw: r["source"]="JW军网"
for r in jd: r["source"]="JD京东"
allr = jw+jd

# 大额取消（-10）
cancel = [r for r in allr if str(r.get("state"))=="-10"]
cancel.sort(key=lambda r: -float(r["amt"]))
print("== 已取消(-10) 明细 ==")
for r in cancel:
    print(f"  {r['source']} {r['code']} {r['amt']} {r['t']} {r.get('proj')}")

# 6月取消
jun_cancel = [r for r in cancel if r["t"][:7]=="2026-06"]
print("\n6月取消", len(jun_cancel), "单", round(sum(float(r['amt']) for r in jun_cancel),2), "元")

# 11月在途
nov_intransit = [r for r in allr if r["t"][:7]=="2026-11" and str(r.get("state")) not in ("50","-10")]
print("\n11月在途", len(nov_intransit), "单", round(sum(float(r['amt']) for r in nov_intransit),2), "元")

# 12月在途
dec = [r for r in allr if r["t"][:7]=="2026-12"]
print("\n12月至今", len(dec), "单", round(sum(float(r['amt']) for r in dec),2), "元")
for r in dec:
    print(f"  {r['source']} {r['code']} {r['amt']} {r['t']} state={r['state']} {r.get('proj')}")

# 超大额单 TOP10
allr.sort(key=lambda r: -float(r["amt"]))
print("\n== 大额单 TOP10 ==")
for r in allr[:10]:
    print(f"  {r['source']} {r['code']} {r['amt']} {r['t']} {r.get('proj')}")
