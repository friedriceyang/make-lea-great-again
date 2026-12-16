# -*- coding: utf-8 -*-
"""05 · 修正当日任务卡 result：指向已存在且可数的 CSV 产物（733 条），并保留报告路径。"""
import os, sqlite3, datetime as dt
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
con = sqlite3.connect(DB, timeout=15)
ts = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
new_result = (
    "生成 733 条过期仍在途询比滚动清单（json/csv/md 留痕）；事务化去重 v37_inquiry 重复询比 1 条"
    "（保留 WEB-20261210-002、删除 WEB-20261214-002），库内总数 762→761、WEB 21→20；"
    "订单仍止于 2026-12-11，未回填 12-12~12-15 订单。"
    "产物 work\\20261215\\05\\expired_inquiry_rollover_20261215.csv、"
    "work\\20261215\\05\\数据治理与重建验收_20261215.md。")
con.execute("UPDATE agent_tasks SET result=?, updated_at=? WHERE task_id=?",
            (new_result, ts, "TASK-05-20261215-0910"))
con.commit()
row = con.execute("SELECT task_id,result FROM agent_tasks WHERE task_id=?",
                  ("TASK-05-20261215-0910",)).fetchone()
print("updated:", row[0])
print(row[1])
con.close()
