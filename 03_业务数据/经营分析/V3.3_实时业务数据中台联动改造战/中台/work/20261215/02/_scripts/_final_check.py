# -*- coding: utf-8 -*-
import os, json, datetime, sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
J = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\02\customer_evidence_20261215.json"
print("ops.db mtime:", datetime.datetime.fromtimestamp(os.path.getmtime(DB)).strftime("%Y-%m-%d %H:%M:%S"))
d = json.load(open(J, encoding="utf-8"))
print("json OK | prospects", len(d["prospects"]), "| redflush", len(d["redflush"]["customers"]), "户", len(d["redflush"]["records"]), "笔")
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
print("ro reopen max(order_date):", con.execute("SELECT MAX(order_date) FROM v37_orders").fetchone()[0])
con.close()
