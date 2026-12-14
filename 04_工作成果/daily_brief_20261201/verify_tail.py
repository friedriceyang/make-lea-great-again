# -*- coding: utf-8 -*-
import csv, io, sys, collections, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数"
det = os.path.join(BASE, "杨帆_2026年11月订单明细_按服务商排序.csv")
rows = list(csv.DictReader(open(det, encoding="utf-8-sig")))
print("明细总行数:", len(rows), "列:", list(rows[0].keys()))
tail = [r for r in rows if r["下单时间"][:10] in ("2026-11-29", "2026-11-30")]
print("tail 行数:", len(tail), "金额合计:", round(sum(float(r["订单金额"]) for r in tail), 2))
by = collections.defaultdict(lambda: [0, 0.0])
for r in tail:
    k = (r["来源"], r["下单时间"][:10])
    by[k][0] += 1; by[k][1] += float(r["订单金额"])
for k, v in sorted(by.items()):
    print(" ", k, v[0], round(v[1], 2))
# 订单号去重检查
codes = [r["订单编号"] for r in tail]
print("tail 去重订单号:", len(set(codes)), "重复:", len(codes) - len(set(codes)))
# 状态分布
st = collections.Counter((r["来源"], r["状态"]) for r in tail)
print("tail 状态:", dict(st))
# 全月口径核对
alln = len(rows); alla = round(sum(float(r["订单金额"]) for r in rows), 2)
print("全月:", alln, alla)
# 28及以前
to28 = [r for r in rows if r["下单时间"][:10] <= "2026-11-28"]
print("to28:", len(to28), round(sum(float(r["订单金额"]) for r in to28), 2))
