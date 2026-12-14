# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
print("=== analysis_reports 最近 6 条 ===")
for r in c.execute("SELECT report_id,title,period,created_at FROM analysis_reports ORDER BY created_at DESC LIMIT 6"):
    print(" | ".join(str(x) for x in r))
print("\n=== 最近完成/更新任务 ===")
for r in c.execute("SELECT task_id,role,title,status,updated_at FROM agent_tasks ORDER BY updated_at DESC LIMIT 12"):
    print(" | ".join(str(x) for x in r))
print("\n=== 驰展/华睿/轻舟行 客户记录 ===")
for r in c.execute("SELECT cust_id,name,amt_wan,orders,last_date,tier,risk_tags,action_status FROM customers WHERE name LIKE '%驰展%' OR name LIKE '%华睿%' OR name LIKE '%轻舟%'"):
    print(" | ".join(str(x) for x in r))
print("\n=== audit_log 最近 8 条 ===")
for r in c.execute("SELECT record_id,table_name,change_type,role,changed_at FROM audit_log ORDER BY changed_at DESC LIMIT 8"):
    print(" | ".join(str(x) for x in r))
con.close()
