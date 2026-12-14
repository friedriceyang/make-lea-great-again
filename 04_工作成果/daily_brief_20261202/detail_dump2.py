# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()

print("=== v37_orders cols ===")
for r in c.execute('PRAGMA table_info("v37_orders")'):
    print(" ", r[1], r[2])

print("\n=== v37_inquiry 临期 TOP15（days_left 升序） ===")
for r in c.execute("""SELECT no,name,buyer,province,deadline,days_left,budget,src,paper_flag,cat_key,status
 FROM v37_inquiry ORDER BY days_left ASC NULLS LAST LIMIT 15"""):
    print(" | ".join(str(x) for x in r))

print("\n=== inquiry 省份分布 TOP10 ===")
for r in c.execute("SELECT province, COUNT(*) FROM v37_inquiry GROUP BY province ORDER BY 2 DESC LIMIT 10"):
    print(" ", r)

print("\n=== A 级客户 13 户 ===")
for r in c.execute("""SELECT cust_id,name,tier,value_priority,action_priority,amt_wan,orders,last_date,research_status,risk_tags
 FROM customers WHERE tier='A' ORDER BY amt_wan DESC"""):
    print(" | ".join(str(x) for x in r))

print("\n=== 高风险红冲 7 户 ===")
for r in c.execute("""SELECT cust_id,name,tier,amt_wan,orders,last_date,risk_tags,action_status
 FROM customers WHERE risk_level LIKE '%红冲%' ORDER BY amt_wan DESC"""):
    print(" | ".join(str(x) for x in r))

print("\n=== action_pool P1 未闭环 ===")
for r in c.execute("""SELECT pool_id,cust_id,opp_type,status,priority,owner_role,next_action FROM action_pool
 WHERE priority='P1' AND status NOT IN ('已合并·关联主记录') ORDER BY status"""):
    print(" | ".join(str(x) for x in r))

print("\n=== orders 按 period 汇总（台账口径） ===")
for r in c.execute("""SELECT period, COUNT(*), ROUND(SUM(amt),2), SUM(ro) FROM orders GROUP BY period ORDER BY period DESC LIMIT 8"""):
    print(" ", r)
con.close()
