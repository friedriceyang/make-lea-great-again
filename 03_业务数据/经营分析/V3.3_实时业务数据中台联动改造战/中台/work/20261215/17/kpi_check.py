# -*- coding: utf-8 -*-
"""KPI 卡口径与库直算比对（去重整单口径）。"""
import sqlite3, os
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect("file:" + os.path.join(ZT, "data", "ops.db") + "?mode=ro", uri=True)
q = lambda s: con.execute(s).fetchall()
print("去重整单 单数/金额:", q("select count(*), round(sum(a),2) from (select amount a from v37_orders group by order_code)"))
print("全表行数/行金额:", q("select count(*), round(sum(amount),2) from v37_orders"))
print("12月 去重:", q("select count(*), round(sum(a),2) from (select amount a from v37_orders where period='2026-12' group by order_code)"))
print("12月 户数:", q("select count(distinct customer_name) from v37_orders where period='2026-12' and customer_name<>''"))
print("状态分布:", q("select status, count(*) from v37_orders group by status"))
print("12-15 当日:", q("select count(*), round(sum(amount),2) from v37_orders where order_date='2026-12-15'"))
print("audit 最近3条:", q("select record_id, role, changed_at from audit_log order by changed_at desc limit 3"))
con.close()