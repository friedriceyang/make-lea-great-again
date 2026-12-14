# -*- coding: utf-8 -*-
import json, io, sys
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
NOV_JW = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数\jw_nov_raw.json"
nov = json.load(open(NOV_JW, encoding="utf-8"))
codes = [str(r.get("code")) for r in nov]
dup = {c: n for c, n in Counter(codes).items() if n > 1}
print("昨日 NOV JW 总行:", len(nov), "唯一号:", len(set(codes)), "重复号:", len(dup))
for c, n in dup.items():
    rows = [r for r in nov if str(r.get("code")) == c]
    for r in rows:
        print(f"  重复 {c} x{n}  amt={r.get('amt')} state={r.get('state')} time={r.get('time')} proj={r.get('proj')}")
# 重复金额合计
dup_amt = 0.0
for c in dup:
    rows = [r for r in nov if str(r.get("code")) == c]
    dup_amt += sum(float(r.get("amt") or 0) for r in rows[1:])
print("重复部分多计金额(元):", round(dup_amt, 2))
