# -*- coding: utf-8 -*-
import os, sqlite3, json, io, datetime as dt
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
c.row_factory = sqlite3.Row
cards = c.execute("SELECT role,task_id FROM agent_tasks WHERE task_id LIKE 'TASK-%-20261215-%' ORDER BY role").fetchall()
print("当日卡:", len(cards))
for x in cards:
    print(" ", dict(x))
print("询比:", c.execute("SELECT COUNT(*) n FROM v37_inquiry").fetchone()["n"],
      "订单:", c.execute("SELECT COUNT(*) n FROM v37_orders").fetchone()["n"],
      "订单max:", c.execute("SELECT MAX(order_date) m FROM v37_orders").fetchone()["m"])
print("audit 05今日:", c.execute("SELECT COUNT(*) n FROM audit_log WHERE role='05杨炒锅' AND changed_at LIKE '2026-12-15%'").fetchone()["n"])
c.close()

rep = os.path.join(BASE, "work", "20261215", "05", "数据治理与重建验收_20261215.md")
print("报告大小:", os.stat(rep).st_size, "B")
snap = json.load(io.open(os.path.join(BASE, "nightcity", "data", "snapshot.json"), encoding="utf-8"))
print("快照 generated_at:", snap["meta"]["generated_at"], "tasks:", len(snap["tasks"]), "tasks_today:", snap.get("tasks_today"))
