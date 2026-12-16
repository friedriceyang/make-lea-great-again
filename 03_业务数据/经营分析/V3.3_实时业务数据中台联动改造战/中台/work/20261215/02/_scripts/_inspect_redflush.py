# -*- coding: utf-8 -*-
"""02杨炒粉 只读：识别晨扫所称「红冲7户、合计 -123,371.48 元」的记录与凭证。
全程 mode=ro + query_only，不写库。
"""
import sqlite3, json, datetime, decimal

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
uri = "file:" + DB.replace("\\", "/") + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.execute("PRAGMA query_only=ON")
cur = con.cursor()
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def q1(sql, args=()):
    try:
        return cur.execute(sql, args).fetchall()
    except Exception as e:
        return [("ERR", str(e))]

print("=== 视图定义（红冲/负金额相关） ===")
for v in ["v_src_orders_neg", "v_dedup_ambiguous", "v_orders_dedup", "v_src_v37_rows"]:
    row = q1("SELECT sql FROM sqlite_master WHERE name=?", (v,))
    print(f"\n[{v}] {row}")

print("\n=== orders 表：amt<0 记录 ===")
rows = q1("SELECT order_id, cust_id, period, channel, product_l1, product_l2, amt, source, ro FROM orders WHERE amt<0 ORDER BY amt")
for r in rows:
    print(r)

print("\n=== orders 负金额汇总（按客户） ===")
for r in q1("SELECT cust_id, COUNT(*), ROUND(SUM(amt),2) FROM orders WHERE amt<0 GROUP BY cust_id ORDER BY SUM(amt)"):
    print(r)

print("\n=== orders 负金额总计 ===")
print(q1("SELECT COUNT(*), ROUND(SUM(amt),2), MIN(amt), MAX(amt) FROM orders WHERE amt<0"))

print("\n=== v37_orders 表：amount<0 记录 ===")
rows = q1("SELECT order_code, source, cust_id, customer_name, order_date, period, amount, proj, channel_cat, status, status_code, batch_note FROM v37_orders WHERE amount<0 ORDER BY amount")
for r in rows:
    print(r)

print("\n=== v37_orders 负金额汇总（按客户） ===")
for r in q1("SELECT cust_id, customer_name, COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE amount<0 GROUP BY cust_id, customer_name ORDER BY SUM(amount)"):
    print(r)

print("\n=== v37_orders 负金额总计 ===")
print(q1("SELECT COUNT(*), ROUND(SUM(amount),2), MIN(amount), MAX(amount) FROM v37_orders WHERE amount<0"))

print("\n=== 文本检索：audit_log / alerts / customers / v37_orders 中含『红冲/冲红/-123371/123,371』 ===")
for r in q1("SELECT log_id, table_name, change_type, before_summary, after_summary, role, task, changed_at FROM audit_log WHERE before_summary LIKE '%红冲%' OR after_summary LIKE '%红冲%' OR before_summary LIKE '%冲红%' OR after_summary LIKE '%冲红%' OR before_summary LIKE '%123,371%' OR after_summary LIKE '%123,371%' OR before_summary LIKE '%123371%' OR after_summary LIKE '%123371%'"):
    print("audit_log:", r)

for r in q1("SELECT alert_id, type, description, source, scope, owner, status, ruling FROM alerts WHERE description LIKE '%红冲%' OR description LIKE '%冲红%' OR description LIKE '%123%'"):
    print("alerts:", r)

print("\n=== customers 中 risk_tags/note 含红冲 ===")
for r in q1("SELECT cust_id, name, risk_level, risk_tags, amt_wan, orders, last_date, note FROM customers WHERE risk_tags LIKE '%红%' OR note LIKE '%红冲%' OR risk_tags LIKE '%冲红%'"):
    print(r)

print("\n=== v37_orders 中 batch_note/status_code 含红冲/作废/退 ===")
for r in q1("SELECT order_code, customer_name, order_date, amount, status, status_code, batch_note FROM v37_orders WHERE batch_note LIKE '%红%' OR status_code LIKE '%红%' OR batch_note LIKE '%退%' OR batch_note LIKE '%作废%' OR status LIKE '%红%'"):
    print(r)

con.close()
print("\n查询时间:", now)
