# -*- coding: utf-8 -*-
import sqlite3, pathlib, datetime, re
DB = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db")
con = sqlite3.connect(DB.as_uri()+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
def q(sql, args=()): return [dict(r) for r in cur.execute(sql, args).fetchall()]

print("=== A. v37_orders period=2026-12 状态分组 ===")
for r in q("SELECT status,status_code,COUNT(*) n,ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' GROUP BY status,status_code ORDER BY n DESC"):
    print(r)
print("12月合计:", q("SELECT COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12'"))

print("\n=== B. 12-12~12-15 订单核验 ===")
print(q("SELECT COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date>='2026-12-12'"))
print("max date:", q("SELECT MAX(order_date) mx, MIN(order_date) mn FROM v37_orders"))

print("\n=== C. 12-11 当日在途（status=进行中）===")
print(q("SELECT COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date='2026-12-11' AND status='进行中'"))
print("12-11 当日全部:", q("SELECT COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE order_date='2026-12-11'"))

print("\n=== D. v37_orders 11月汇总（后台口径对照）===")
print(q("SELECT COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-11'"))

print("\n=== E. inquiry WEB 计数 ===")
print("inq_id WEB-:", q("SELECT COUNT(*) n FROM v37_inquiry WHERE inq_id LIKE 'WEB-%'"))
print("src web核验:", q("SELECT COUNT(*) n FROM v37_inquiry WHERE src='web核验'"))

print("\n=== F. 三单宽松搜 ===")
print("inq_id 前缀样本:", q("SELECT substr(inq_id,1,1) p, COUNT(*) n FROM v37_inquiry GROUP BY p"))
print("no 样本非空:", q("SELECT inq_id,no,name FROM v37_inquiry WHERE no<>'' LIMIT 10"))
for kw in ('70193','70484','70441','成渝中线','沈铁四电','深江'):
    rows = q("SELECT inq_id,no,name,buyer,deadline,budget,src,status FROM v37_inquiry WHERE inq_id LIKE ? OR no LIKE ? OR name LIKE ? OR remark LIKE ? OR buyer LIKE ?",
             ['%'+kw+'%']*5)
    print(kw, "->", rows)

print("\n=== G. deadline 可解析性 / 过期 ===")
rows = q("SELECT inq_id,deadline,status,budget,name FROM v37_inquiry")
import datetime as dt
base = dt.date(2026,12,15)
parsed=0; expired=0; future=0; unparsed=0; expired_active=0
buckets={'0-3天':0,'4-7天':0,'8-15天':0,'16-30天':0,'>30天':0}
unparsed_samples=[]
for r in rows:
    dl=r['deadline'] or ''
    m=re.match(r'^(\d{4}-\d{2}-\d{2})', dl.strip())
    if not m:
        unparsed+=1
        if len(unparsed_samples)<8: unparsed_samples.append((r['inq_id'],dl[:40]))
        continue
    d=dt.date.fromisoformat(m.group(1)); parsed+=1
    if d < base:
        expired+=1
        if r['status']=='进行中': expired_active+=1
        age=(base-d).days
        if age<=3: buckets['0-3天']+=1
        elif age<=7: buckets['4-7天']+=1
        elif age<=15: buckets['8-15天']+=1
        elif age<=30: buckets['16-30天']+=1
        else: buckets['>30天']+=1
    else:
        future+=1
print("parsed=",parsed,"expired=",expired,"expired_active=",expired_active,"future=",future,"unparsed=",unparsed)
print("buckets=",buckets)
print("unparsed samples=",unparsed_samples)

print("\n=== H. orders 重复 order_id（同号识别）===")
for r in q("SELECT order_id, COUNT(*) n, COUNT(DISTINCT cust_id) custs, ROUND(SUM(amt),2) amt FROM orders GROUP BY order_id HAVING n>1 ORDER BY n DESC LIMIT 20"):
    print(r)

print("\n=== I. 红冲按户汇总 ===")
for r in q("SELECT cust_id, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders WHERE amt<0 GROUP BY cust_id ORDER BY amt"):
    print(r)
print("红冲总额:", q("SELECT COUNT(*) n, COUNT(DISTINCT cust_id) custs, ROUND(SUM(amt),2) amt FROM orders WHERE amt<0"))
con.close()
