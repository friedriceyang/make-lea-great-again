# -*- coding: utf-8 -*-
import sqlite3, datetime
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
cur = con.cursor()
now = datetime.datetime(2026,12,3,8,35,30)
rows = cur.execute("SELECT deadline, cat_key, paper_flag FROM v37_inquiry").fetchall()
exp=0; unexp=0; unexp_rows=[]
for dl,cat,pf in rows:
    try:
        d=datetime.datetime.strptime(dl[:19], "%Y-%m-%d %H:%M:%S")
    except:
        exp+=1; continue
    if d < now: exp+=1
    else:
        unexp+=1; unexp_rows.append((dl,cat,pf))
print("总数:", len(rows), "过期:", exp, "未过期:", unexp)
print("\n未过期明细:")
for r in sorted(unexp_rows):
    print(" ", r)
print("\ncat_key 分布(全部):")
for r in cur.execute("SELECT cat_key, COUNT(*) c FROM v37_inquiry GROUP BY cat_key ORDER BY c DESC"):
    print(dict(zip(["cat","c"],r)))
con.close()
