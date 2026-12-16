# -*- coding: utf-8 -*-
import sqlite3, os, json
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
cur = con.cursor()
codes = ["20261212082217934001","20261212082139921001","20261213103537197001","20261213201908201001",
"20261214154345248001","20261214105254421001","20261214101658859001","1TY202411-CG86-11",
"TY202411-CG86-10","TY202411-CG86-9","352038807821","352380224019"]
for c in codes:
    r = cur.execute("""select order_code,source,customer_name,order_date,period,amount,proj,
        address,contact,phone,status,status_code,fetched_at,batch_note from v37_orders where order_code=?""",(c,)).fetchone()
    print(r)
print("== audit last")
for r in cur.execute("select record_id,table_name,change_type,role,task,changed_at,basis from audit_log order by log_id desc limit 2"):
    print(r)
print("== totals")
print(cur.execute("select count(*),round(sum(amount),2),max(order_date) from v37_orders").fetchone())
print(cur.execute("select source,count(*),round(sum(amount),2) from v37_orders group by source").fetchall())
con.close()
