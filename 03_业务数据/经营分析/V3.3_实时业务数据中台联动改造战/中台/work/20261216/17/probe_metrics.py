import sqlite3, json
m=r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
c=sqlite3.connect(m+r"\data\ops.db"); c.row_factory=sqlite3.Row
print("backend_monthly:")
for r in c.execute("select id,source,period,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt from backend_monthly order by id"):
    print(dict(r))
print("daily 12-16:")
for r in c.execute("select order_date,count(*) n,round(sum(amount),2) a from v37_orders where period='2026-12' group by order_date order by order_date"):
    print(dict(r))
print("daily by source 12-16:")
for r in c.execute("select source,count(*) n,round(sum(amount),2) a from v37_orders where period='2026-12' and order_date='2026-12-16' group by source"):
    print(dict(r))
print("today orders:")
for r in c.execute("select order_code,source,customer_name,amount,proj,status from v37_orders where period='2026-12' and order_date='2026-12-16' order by source,amount desc"):
    print(dict(r))
