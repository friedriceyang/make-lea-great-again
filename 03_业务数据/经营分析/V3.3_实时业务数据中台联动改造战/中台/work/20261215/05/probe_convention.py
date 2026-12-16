# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
c = sqlite3.connect(DB)
cur = c.cursor()
print("=== no 非空样例 ===")
for r in cur.execute("SELECT inq_id,no,cat_key,paper_flag,paper_kind FROM v37_inquiry WHERE no!='' LIMIT 12"):
    print(r)
print("\n=== paper_flag 分布 ===")
for r in cur.execute("SELECT paper_flag,count(*) FROM v37_inquiry GROUP BY paper_flag"):
    print(r)
print("\n=== 办公纸品/耗材 paper_flag 样例 ===")
for r in cur.execute("SELECT inq_id,paper_flag,paper_kind FROM v37_inquiry WHERE cat_key='办公纸品/耗材' LIMIT 10"):
    print(r)
print("\n=== 反拍单在 no 还是 remark (WEB-20261213-007) ===")
for r in cur.execute("SELECT inq_id,no,remark FROM v37_inquiry WHERE inq_id='WEB-20261213-007'"):
    print(r)
c.close()
