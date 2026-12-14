# -*- coding: utf-8 -*-
import sqlite3, io, sys, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
today = "2026-12-02"
print("inquiry 总数:", c.execute("SELECT COUNT(*) FROM v37_inquiry").fetchone()[0])
print("paper_flag=1:", c.execute("SELECT COUNT(*) FROM v37_inquiry WHERE paper_flag=1").fetchone()[0])
print("deadline 为空:", c.execute("SELECT COUNT(*) FROM v37_inquiry WHERE deadline IS NULL OR deadline=''").fetchone()[0])
print("已过期(deadline<今天):", c.execute("SELECT COUNT(*) FROM v37_inquiry WHERE deadline<>'' AND deadline<?", (today,)).fetchone()[0])
print("未过期(deadline>=今天):", c.execute("SELECT COUNT(*) FROM v37_inquiry WHERE deadline>=?", (today,)).fetchone()[0])
print("pub 日期范围:")
for r in c.execute("SELECT MIN(pub), MAX(pub) FROM v37_inquiry"):
    print(" ", r)
print("\n未过期 TOP10:")
for r in c.execute("""SELECT no,name,buyer,province,deadline,days_left,budget,src,cat_key FROM v37_inquiry
 WHERE deadline>=? ORDER BY days_left ASC LIMIT 10""", (today,)):
    print(" | ".join(str(x) for x in r))
print("\ncat_key 分布 TOP10:")
for r in c.execute("SELECT cat_key, COUNT(*) FROM v37_inquiry GROUP BY cat_key ORDER BY 2 DESC LIMIT 10"):
    print(" ", r)
print("\nv37_orders order_date 范围:")
for r in c.execute("SELECT MIN(order_date), MAX(order_date), COUNT(*) FROM v37_orders"):
    print(" ", r)
print("\nv37_orders 11 月行数/金额:")
for r in c.execute("SELECT period, COUNT(*), ROUND(SUM(amount),2) FROM v37_orders GROUP BY period ORDER BY period DESC LIMIT 5"):
    print(" ", r)
con.close()
