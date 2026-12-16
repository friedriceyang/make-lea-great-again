# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
cur = con.cursor()
for col in ["status_code", "channel_cat", "cust_id", "period", "source", "paper_flag", "sku_num"]:
    print("==", col)
    for r in cur.execute("select %s, count(*) from v37_orders group by %s order by 2 desc limit 8" % (col, col)):
        print("  ", r)
print("== cust_id sample non-empty")
for r in cur.execute("select distinct cust_id from v37_orders where cust_id is not null and cust_id<>'' limit 5"):
    print("  ", r)
print("== channel_cat sample")
for r in cur.execute("select distinct channel_cat from v37_orders where channel_cat is not null and channel_cat<>'' limit 8"):
    print("  ", r)
print("== audit change_type")
for r in cur.execute("select change_type,count(*) from audit_log group by change_type"):
    print("  ", r)
con.close()
