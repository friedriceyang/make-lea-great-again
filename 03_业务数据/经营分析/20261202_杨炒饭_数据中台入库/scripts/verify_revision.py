# -*- coding: utf-8 -*-
import json, os, sys, io, sqlite3, hashlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

JSON = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\入库结果_20261202.json"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
SNAP = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\snapshot.json"
JS = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\data.js"
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"

d = json.load(open(JSON, encoding="utf-8"))
print("JSON 合法；数值字段复核：")
print("  before:", d["before_first_write"])
print("  after:", d["after_final"])
print("  delta:", d["delta"])
print("  12月合计行:", [r for r in d["backend_batch_rows"] if r["period"]=="2026-12" and r["source"].startswith("合计")])

c = sqlite3.connect(DB)
print("\nops.db 行数复核（应 2525/2221/33/476）：")
for t, exp in [("v37_orders",2525),("orders",2221),("backend_monthly",33),("audit_log",476)]:
    n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t}: {n} {'OK' if n==exp else 'MISMATCH'}")
print("  12月 v37:", c.execute("SELECT COUNT(*),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12'").fetchone())
c.close()

for p in [DB, SNAP, JS, CSV]:
    print(os.path.basename(p), "mtime:", os.path.getmtime(p), "size:", os.path.getsize(p))
