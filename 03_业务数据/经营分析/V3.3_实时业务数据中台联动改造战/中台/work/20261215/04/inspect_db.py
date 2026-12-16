# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
p = os.path.join(ZT, "data", "ops.db")
c = sqlite3.connect(p)
cur = c.cursor()
tables = [r[0] for r in cur.execute("select name from sqlite_master where type='table' order by name")]
print("tables:", tables)
print("--- orders schema ---")
for r in cur.execute("PRAGMA table_info(v37_orders)"):
    print(r)
print("--- count ---", cur.execute("select count(*) from v37_orders").fetchone())
print("--- max date ---", cur.execute("select max(order_date) from v37_orders").fetchone())
print("--- status ---", cur.execute("select status,count(*) from v37_orders group by status").fetchall())
print("--- source ---", cur.execute("select source,count(*) from v37_orders group by source").fetchall())
print("--- amount sum ---", cur.execute("select round(sum(amount),2) from v37_orders").fetchone())
print("--- sample latest ---")
for r in cur.execute("""select order_code,source,customer_name,order_date,period,amount,proj,channel_cat,
    sku,sku_num,paper_flag,paper_kind,address,contact,phone,status,fetched_at,batch_note
    from v37_orders order by order_date desc limit 6"""):
    print(r)
# audit_log schema
if "audit_log" in tables:
    print("--- audit_log schema ---")
    for r in cur.execute("PRAGMA table_info(audit_log)"):
        print(r)
    print("--- audit_log recent ---")
    for r in cur.execute("select * from audit_log order by rowid desc limit 8"):
        print(r)
else:
    print("NO audit_log table")
# existing codes check
codes = ["20261212082217934001","20261212082139921001","20261213103537197001","20261213201908201001",
"20261214154345248001","20261214105254421001","20261214101658859001","1TY202411-CG86-11",
"TY202411-CG86-10","TY202411-CG86-9","352038807821","352380224019"]
for code in codes:
    n = cur.execute("select count(*) from v37_orders where order_code=?", (code,)).fetchone()[0]
    print("EXIST", code, n)
# per date counts
print("--- by date (last 5) ---")
for r in cur.execute("select order_date,count(*),round(sum(amount),2) from v37_orders group by order_date order by order_date desc limit 5"):
    print(r)
c.close()
