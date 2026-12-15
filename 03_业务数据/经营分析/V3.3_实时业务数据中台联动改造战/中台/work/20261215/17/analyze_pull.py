# -*- coding: utf-8 -*-
"""17:00 取数复盘：分源/分日核对，检查 JD 覆盖是否回溯到 12-01，输出当日与本月合计。"""
import json, os, collections, decimal

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC = os.path.join(ZT, "work", "20261215", "17", "g3_orders_pull_20261215_1700.json")
D = decimal.Decimal

src = json.load(open(SRC, encoding="utf-8"))
jw, jd = src["jw_orders"], src["jd_orders"]

def add(rows, getdate, getamt):
    by = collections.defaultdict(lambda: [0, D("0")])
    for r in rows:
        d = getdate(r)
        by[d][0] += 1
        by[d][1] += D(str(getamt(r) or 0))
    return by

bjw = add(jw, lambda r: (r["orderTime"] or "")[:10], lambda r: r["price"])
bjd = add(jd, lambda r: r["orderTimeBJTDate"], lambda r: r["price"])

print("JW 天数", len(bjw), "最早", min(bjw), "最晚", max(bjw))
print("JD 天数", len(bjd), "最早", min(bjd), "最晚", max(bjd))

allc = collections.defaultdict(lambda: [0, D("0"), 0, D("0")])
for bj, tag in ((bjw, "JW"), (bjd, "JD")):
    for d, (c, a) in bj.items():
        allc[d][0] += c; allc[d][1] += a
        if tag == "JW": allc[d][2] += c; allc[d][3] += a

print("\n日期 | 合计单/额 | JW单/额 | JD单/额")
tot_c = 0; tot_a = D("0")
for d in sorted(allc):
    c, a = allc[d][0], allc[d][1]
    jwc = allc[d][2]; jwa = allc[d][3]
    tot_c += c; tot_a += a
    print("%s | %d / %.2f | %d / %.2f | %d / %.2f" % (d, c, a, jwc, jwa, c - jwc, a - jwa))

print("\n本月合计(DEC 01-15): %d 单 / %.2f 元" % (tot_c, tot_a))
print("JW 合计: %d 单 / %.2f" % (sum(x[0] for x in bjw.values()), sum(x[1] for x in bjw.values())))
print("JD 合计: %d 单 / %.2f" % (sum(x[0] for x in bjd.values()), sum(x[1] for x in bjd.values())))
today = "2026-12-15"
print("\n当日 %s: %d 单 / %.2f 元" % (today, allc[today][0], allc[today][1]))
print("当日明细:")
for r in jw:
    if (r["orderTime"] or "")[:10] == today:
        print("  JW", r["orderCode"], r["project"], r["price"])
for r in jd:
    if r["orderTimeBJTDate"] == today:
        print("  JD", r["jdOrderId"], r["project"], r["shop"], r["price"])