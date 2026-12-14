# -*- coding: utf-8 -*-
"""入库前预检（只读）：未命中行分布、口径核对、服务状态、现有快照口径。"""
import csv, sqlite3, json, urllib.request, os
from collections import defaultdict

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
SNAP = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json"

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print("CSV 总行数:", len(rows))

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
existing = {(r["source"], r["order_code"], r["order_date"]) for r in
            c.execute("SELECT source,order_code,order_date FROM v37_orders")}
existing_codes = {r[0] for r in c.execute("SELECT order_code FROM v37_orders")}

miss = [r for r in rows if (r["来源"], r["订单编号"], r["下单时间"][:10]) not in existing]
print("未命中(待插入)行数:", len(miss))

by = defaultdict(lambda: [0, 0.0])
for r in miss:
    k = (r["下单时间"][:7], r["来源"])
    by[k][0] += 1; by[k][1] += float(r["订单金额"])
for k, v in sorted(by.items()):
    print("  待插入", k, v[0], round(v[1], 2))

# 按 period/source 汇总全量 CSV（入库后 v37 新增行的应有聚合）
agg = defaultdict(lambda: [0, 0.0])
for r in rows:
    k = (r["下单时间"][:7], r["来源"])
    agg[k][0] += 1; agg[k][1] += float(r["订单金额"])
print("\nCSV 全量按期间×来源:")
for k, v in sorted(agg.items()):
    print(" ", k, v[0], round(v[1], 2))

# 12 月按日 + 状态
dec = [r for r in rows if r["下单时间"] >= "2026-12-01"]
print("\n12月开局:", len(dec), round(sum(float(r["订单金额"]) for r in dec), 2))
for day in ("2026-12-01", "2026-12-02"):
    d = [r for r in dec if r["下单时间"][:10] == day]
    print(" ", day, len(d), round(sum(float(r["订单金额"]) for r in d), 2))
st = defaultdict(lambda: [0, 0.0])
for r in dec:
    k = r["来源"] + "·" + r["状态"]
    st[k][0] += 1; st[k][1] += float(r["订单金额"])
for k, v in sorted(st.items()):
    print("   ", k, v[0], round(v[1], 2))

# 单号跨源/跨日期碰撞检查
code_dates = defaultdict(set)
for r in rows:
    code_dates[r["订单编号"]].add((r["来源"], r["下单时间"][:10]))
collide = {k: v for k, v in code_dates.items() if len(v) > 1}
print("\nCSV 内同单号多来源/多日期:", len(collide))

# 既有库 11/12 月 v37 分布
print("\n既有 v37_orders 2026-11/12:")
for r in c.execute("SELECT period,source,COUNT(*) n,ROUND(SUM(amount),2) a FROM v37_orders WHERE period>='2026-11' GROUP BY period,source"):
    print(" ", dict(r))
print("\n既有 backend_monthly 2026-11/12:")
for r in c.execute("SELECT period,source,order_cnt,amt,basis FROM backend_monthly WHERE period>='2026-11' ORDER BY period,source"):
    print(" ", dict(r))

# 服务端口
for url in ["http://127.0.0.1:8899/", "http://127.0.0.1:8899/data/snapshot.json"]:
    try:
        with urllib.request.urlopen(url, timeout=4) as resp:
            print("\nHTTP", url, resp.status, "bytes", len(resp.read()))
    except Exception as e:
        print("\nHTTP", url, "ERR", repr(e))

if os.path.exists(SNAP):
    d = json.load(open(SNAP, encoding="utf-8"))
    print("\nsnapshot v37_summary monthly:", d["v37_summary"]["monthly"])
    print("snapshot backend total:", d["backend"]["total"])
    print("snapshot backend monthly periods:", [m["period"] for m in d["backend"]["monthly"]])
c.close()
