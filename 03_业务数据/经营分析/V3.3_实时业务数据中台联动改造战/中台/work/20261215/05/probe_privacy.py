# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
c = sqlite3.connect(DB)
cur = c.cursor()
ids = ["WEB-20261214-004", "WEB-20261214-002", "WEB-20261214-005",
       "WEB-20261215-001", "WEB-20261215-002"]
cur.execute("SELECT inq_id, contact, phone FROM v37_inquiry WHERE inq_id IN (%s)" % ",".join("?"*len(ids)), ids)
for r in cur.fetchall():
    print(r, "OK" if not r[1] and not r[2] else "!! 非空")
cur.execute("SELECT count(*) FROM v37_inquiry WHERE contact IS NOT NULL AND contact!=''")
print("全库 contact 非空行数:", cur.fetchone()[0])
cur.execute("SELECT count(*) FROM v37_inquiry WHERE phone IS NOT NULL AND phone!=''")
print("全库 phone 非空行数:", cur.fetchone()[0])
c.close()
