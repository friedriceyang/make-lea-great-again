# -*- coding: utf-8 -*-
import sqlite3, os, json
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
c = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
codes = ["20261212082217934001","20261212082139921001","20261213103537197001","20261213201908201001",
"20261214154345248001","20261214105254421001","20261214101658859001","1TY202411-CG86-11",
"TY202411-CG86-10","TY202411-CG86-9","352038807821","352380224019"]
q = "select order_code,source,order_date,amount,proj,customer_name from v37_orders where order_code in (%s)" % ",".join("?"*len(codes))
rows = c.execute(q, codes).fetchall()
tot = 0
for r in rows:
    print(r)
    tot += r[3]
print("NEW SUM:", round(tot, 2))
print("total rows:", c.execute("select count(*) from v37_orders").fetchone()[0])
print("sum all:", c.execute("select round(sum(amount),2) from v37_orders").fetchone()[0])
print("max date:", c.execute("select max(order_date) from v37_orders").fetchone()[0])
c.close()
