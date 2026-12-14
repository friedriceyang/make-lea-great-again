# -*- coding: utf-8 -*-
"""比对写前备份与 live 库：历史期(<=2026-10)行数/金额必须一致；列出 11/12 月差异。"""
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BAK = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\backup\ops_pre_中台补数20261202.db"
LIVE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

def agg(db):
    c = sqlite3.connect(db)
    d = {}
    for r in c.execute("SELECT period, source, COUNT(*) n, ROUND(SUM(amount),2) a FROM v37_orders GROUP BY period, source"):
        d[(r[0], r[1])] = (r[2], r[3])
    c.close(); return d

b, l = agg(BAK), agg(LIVE)
print("历史期(<=2026-10) 比对：")
ok = True
for k in sorted(set(b) | set(l)):
    if k[0] <= "2026-10":
        same = b.get(k) == l.get(k)
        ok &= same
        print(f"  {k} 备份={b.get(k)} live={l.get(k)} {'OK' if same else 'DIFF!'}")
print("历史全部一致:", ok)

print("\n11/12 月差异（应为本次新增）：")
for k in sorted(set(b) | set(l)):
    if k[0] >= "2026-11":
        print(f"  {k} 备份={b.get(k)} live={l.get(k)}")

# backend_monthly 历史行比对
def be(db):
    c = sqlite3.connect(db)
    d = {(r[0], r[1]): (r[2], round(r[3] or 0, 2)) for r in
         c.execute("SELECT period, source, order_cnt, amt FROM backend_monthly")}
    c.close(); return d
bb, bl = be(BAK), be(LIVE)
print("\nbackend_monthly 旧行保留核对（备份键是否都在 live）：")
for k, v in bb.items():
    print(f"  {k} {v} -> live {bl.get(k)} {'OK' if bl.get(k)==v else 'CHANGED!'}")
print("\nbackend_monthly live 新增键：")
for k in sorted(set(bl) - set(bb)):
    print(f"  {k} {bl[k]}")
