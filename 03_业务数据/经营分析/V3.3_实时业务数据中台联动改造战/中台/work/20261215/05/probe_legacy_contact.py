# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
c = sqlite3.connect(DB)
cur = c.cursor()
print("=== contact/phone 非空样例（前 6 行） ===")
for r in cur.execute("SELECT inq_id,name,contact,phone FROM v37_inquiry WHERE contact!='' OR phone!='' LIMIT 6"):
    print(r)
print("\n=== 非空行按 inq_id 前缀分布 ===")
for r in cur.execute("SELECT substr(inq_id,1,11) p, count(*) FROM v37_inquiry WHERE contact!='' OR phone!='' GROUP BY p"):
    print(r)
c.close()
