import sqlite3, json, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db")); cur = con.cursor()
pull_codes = set()
an = json.load(open(os.path.join(ZT, "work", "20261230", "17", "analyze_pull_20261230.json"), encoding="utf-8"))
# db dec codes not in pull
import json as j
src = j.load(open(os.path.join(ZT, "work", "20261230", "17", "g3_orders_pull_20261230_17.json"), encoding="utf-8"))
for r in cur.execute("select order_code, source, order_date, amount, proj, status from v37_orders where period='2026-12' and order_code in ('352426834322','352485003133')"):
    print("db_only:", r)
print("Dec 12-29/12-30 in DB:", cur.execute("select count(*), coalesce(sum(amount),0) from v37_orders where period='2026-12' and order_date>='2026-12-29'").fetchone())
print("audit today latest:", cur.execute("select record_id, role, task, changed_at from audit_log where changed_at>='2026-12-30 17:00' order by changed_at").fetchall())
con.close()
