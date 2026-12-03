# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== v37_inquiry 列 ==")
print([c[1] for c in cur.execute("PRAGMA table_info(v37_inquiry)")])
try:
    for r in cur.execute("SELECT COUNT(*) total, SUM(CASE WHEN paper_flag=1 THEN 1 ELSE 0 END) paper FROM v37_inquiry"):
        print(dict(r))
    # 过期字段探测
    cols=[c[1] for c in cur.execute("PRAGMA table_info(v37_inquiry)")]
    exp = next((c for c in cols if "expir" in c.lower() or "过期" in c or "deadline" in c.lower() or "end" in c.lower()), None)
    print("过期列:", exp)
    if exp:
        for r in cur.execute(f"SELECT {exp}, COUNT(*) c FROM v37_inquiry GROUP BY {exp}"):
            print(dict(r))
except Exception as e:
    print("err", e)

print("\n== action_pool 分级(source/type) ==")
for r in cur.execute("SELECT opp_type, COUNT(*) c FROM action_pool GROUP BY opp_type ORDER BY c DESC"):
    print(dict(r))

print("\n== opportunities source 分布 ==")
for r in cur.execute("SELECT source, COUNT(*) c FROM opportunities GROUP BY source"):
    print(dict(r))

print("\n== sku_checks 状态 ==")
try:
    for r in cur.execute("SELECT * FROM sku_checks"):
        d=dict(r); print(json.dumps(d,ensure_ascii=False,default=str)[:180])
except Exception as e:
    print("err",e)

con.close()
