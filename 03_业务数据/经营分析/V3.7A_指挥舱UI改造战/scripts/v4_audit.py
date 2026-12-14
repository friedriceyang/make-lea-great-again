# -*- coding: utf-8 -*-
import sqlite3, json
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; cur = con.cursor()

# 表计数
for t in ["customers","opportunities","action_cards","action_pool","agent_tasks","approvals","alerts","sku_checks","v37_orders"]:
    n = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t, n)

# 重复 task_id 检查
dup = cur.execute("SELECT task_id,COUNT(*) n FROM agent_tasks GROUP BY task_id HAVING n>1").fetchall()
print("dup task_id:", [dict(r) for r in dup])

# 重复 cust 行动卡检查
dup_pool = cur.execute("SELECT cust_id,COUNT(*) n FROM action_pool GROUP BY cust_id HAVING n>1").fetchall()
print("dup pool cust:", [dict(r) for r in dup_pool])

# 任务状态分布
print("\ntask status:")
for r in cur.execute("SELECT status,COUNT(*) n FROM agent_tasks GROUP BY status").fetchall():
    print(dict(r))

# v37 11月成交客户数与金额（增长/下降信号口径）
print("\nv37 11月客户:")
rows = cur.execute("""SELECT cust_id,name,fy_order_amt,paper_rows,region,strategy_tag,monthly_json
 FROM v37_cust_profile WHERE monthly_json LIKE '%2026-11%' ORDER BY fy_order_amt DESC""").fetchall()
for r in rows:
    d = dict(r); mj = json.loads(d.pop("monthly_json"))
    nov = mj.get("2026-11"); oct = mj.get("2026-10")
    print(d["cust_id"], d["name"], "11月=",nov, "10月=",oct, "纸品=",d["paper_rows"], d["region"], d["strategy_tag"])
con.close()
