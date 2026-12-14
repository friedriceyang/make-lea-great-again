# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_4月至今订单重算\底稿"
NOV_JW = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数\jw_nov_raw.json"

today_jw = {r["code"]: r for r in json.load(open(f"{BASE}\\jw_raw.json", encoding="utf-8")) if r["t"][:7] == "2026-11"}
nov = json.load(open(NOV_JW, encoding="utf-8"))
print("今日 11月 JW:", len(today_jw), " 昨日 NOV JW:", len(nov))

# 昨日字段: id, code, amt, time, plat, proj, state, sp
y_codes = {str(r.get("code")): r for r in nov}
t_codes = set(today_jw.keys())
y_set = set(y_codes.keys())

only_y = y_set - t_codes
only_t = t_codes - y_set
print("昨日有今日无:", len(only_y))
for c in only_y:
    r = y_codes[c]
    print("  -", c, r.get("amt"), r.get("time"), r.get("state"), r.get("proj"))
print("今日有昨日无:", len(only_t))
for c in only_t:
    r = today_jw[c]
    print("  +", c, r["amt"], r["t"], r["state"], r["proj"])

# 金额汇总对比
def amt(rows, k):
    return round(sum(float(x.get(k) or 0) for x in rows), 2)
print("昨日 JW 11月金额:", amt(nov, "amt"))
print("今日 JW 11月金额:", round(sum(float(r["amt"]) for r in today_jw.values()), 2))
