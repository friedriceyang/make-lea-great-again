# -*- coding: utf-8 -*-
import sqlite3, os, json
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
conn = sqlite3.connect(os.path.join(BASE, "data", "ops.db"))
conn.row_factory = sqlite3.Row
r = conn.execute("SELECT * FROM customers WHERE cust_id=?", ("B3797-YNA570",)).fetchone()
print("客户行存在:", r is not None)
if r:
    for k in r.keys():
        print(f"  {k} = {r[k]!r}")
print("\n订单笔数:", conn.execute("SELECT count(*) FROM orders WHERE cust_id=?", ("B3797-YNA570",)).fetchone()[0])
print("\n该客户在V3.1 CSV中的记录核对：")
import csv
v31 = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\数据底座\客户经营主表.csv"
if os.path.exists(v31):
    with open(v31, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("客户编码") == "B3797-YNA570" or row.get("cust_id") == "B3797-YNA570":
                print(json.dumps(row, ensure_ascii=False))
