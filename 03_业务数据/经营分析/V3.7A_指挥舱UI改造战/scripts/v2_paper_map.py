# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()
cols = [c[1] for c in cur.execute("PRAGMA table_info(v37_orders)").fetchall()]
print("v37 cols:", cols)
for cid in ["B3797-YNA570","B3703-HLA462","B1089-JSB035"]:
    print("\n####", cid)
    rows = cur.execute("""SELECT order_code,order_date,amount,sku,sku_num,paper_flag,paper_kind,address,phone
        FROM v37_orders WHERE cust_id=? ORDER BY order_date""", (cid,)).fetchall()
    print("total rows:", len(rows))
    paper = [dict(r) for r in rows if r["paper_flag"] in (1,"1",True) or (r["paper_kind"] and str(r["paper_kind"]).strip())]
    print("paper rows:", len(paper))
    for p in paper:
        print("  ", json.dumps(p, ensure_ascii=False, default=str))
con.close()
