# -*- coding: utf-8 -*-
import os, sqlite3, datetime as dt, json, io
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
c.row_factory = sqlite3.Row

print("orders max(order_date):", c.execute("SELECT MAX(order_date) m FROM v37_orders").fetchone()["m"])
print("orders count:", c.execute("SELECT COUNT(*) n FROM v37_orders").fetchone()["n"])
print("inquiry total:", c.execute("SELECT COUNT(*) n FROM v37_inquiry").fetchone()["n"])
print("WEB:", c.execute("SELECT COUNT(*) n FROM v37_inquiry WHERE inq_id LIKE 'WEB-%'").fetchone()["n"])
print("重庆理工:", [r["inq_id"] for r in c.execute("SELECT inq_id FROM v37_inquiry WHERE buyer='重庆理工大学'")])
print("audit 今日05:", c.execute("SELECT COUNT(*) n FROM audit_log WHERE role='05杨炒锅' AND changed_at LIKE '2026-12-15%'").fetchone()["n"])
print("tasks 今日05:", c.execute("SELECT COUNT(*) n FROM agent_tasks WHERE role='05杨炒锅' AND created_at LIKE '2026-12-15%'").fetchone()["n"])
print("v37_match 行数:", c.execute("SELECT COUNT(*) n FROM v37_match").fetchone()["n"])

for rel in ("work\\20261215\\05\\数据治理与重建验收_20261215.md",
            "work\\20261215\\05\\expired_inquiry_rollover_20261215.json",
            "work\\20261215\\05\\expired_inquiry_rollover_20261215.csv",
            "work\\20261215\\05\\expired_inquiry_rollover_20261215.md",
            "work\\20261215\\05\\dedup_removed_rows.json",
            "work\\20261215\\05\\triple_rebuild_evidence.json",
            "work\\20261215\\05\\http_evidence_20261215.json"):
    p = os.path.join(BASE, rel)
    print(("OK  " if os.path.isfile(p) and os.stat(p).st_size > 0 else "MISS"), rel, os.stat(p).st_size if os.path.isfile(p) else "")
c.close()
