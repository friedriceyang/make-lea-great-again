import sqlite3, json, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect(os.path.join(ZT, "data", "ops.db")); cur = con.cursor()
print("== Dec daily ==")
for r in cur.execute("select order_date, count(distinct order_code), round(sum(amount),2) from v37_orders where period='2026-12' group by order_date order by order_date"):
    print("|", r[0][5:], "|", r[1], "|", f"{r[2]:,.2f} |")
print("== Nov ==", cur.execute("select count(distinct order_code), round(sum(amount),2) from v37_orders where period='2026-11'").fetchone())
print("== Dec status split ==")
for r in cur.execute("select status,count(distinct order_code),round(sum(amount),2) from v37_orders where period='2026-12' group by status"):
    print(r)
print("== top 5 Dec ==")
for r in cur.execute("select order_date, source, order_code, amount, proj from v37_orders where period='2026-12' order by amount desc limit 5"):
    print(r)
con.close()
for f in ["work/20261230/06/经营复算_20261230.json", "work/20261230/04/order_recheck_20261230.json", "work/20261230/00/scan_summary_20261230.json"]:
    p = os.path.join(ZT, f)
    print("==", f, "==")
    print(open(p, encoding="utf-8").read()[:2500])
