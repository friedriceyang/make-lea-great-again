# -*- coding: utf-8 -*-
import os, json, io, sqlite3
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
WORK5 = os.path.join(BASE, "work", "20261215", "05")

c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
c.row_factory = sqlite3.Row

print("=== audit_log 今日 05 记录 ===")
for r in c.execute("SELECT record_id,table_name,change_type,role,task,changed_at,basis FROM audit_log WHERE role='05杨炒锅' AND changed_at LIKE '2026-12-15%' ORDER BY log_id DESC"):
    print(dict(r))

print("\n=== agent_tasks 今日 05 记录 ===")
for r in c.execute("SELECT task_id,role,title,status,result,created_at,updated_at FROM agent_tasks WHERE role='05杨炒锅' AND created_at LIKE '2026-12-15%' ORDER BY rowid DESC"):
    print(dict(r))

print("\n=== v37_match 中两编号 ===")
for iid in ("WEB-20261210-002", "WEB-20261214-002"):
    n = c.execute("SELECT COUNT(*) n FROM v37_match WHERE inq_id=?", (iid,)).fetchone()["n"]
    print(" ", iid, n)

c.close()

# 清单分桶核对
d = json.load(io.open(os.path.join(WORK5, "expired_inquiry_rollover_20261215.json"), encoding="utf-8"))
print("\n=== 过期清单分桶 ===")
print("  total:", d["meta"]["total_expired"], "预算合计:", d["meta"]["total_budget"])
print("  buckets:", json.dumps(d["aging_buckets"], ensure_ascii=False))
print("  bucket_amt:", json.dumps(d["bucket_budget"], ensure_ascii=False))
print("\n=== 重点三单 ===")
for x in d["focus_inquiries"]:
    print(" ", x["inq_id"], x["buyer"], x["deadline"], x["budget"], "age=", x["age_days"])

# 与 06 报告口径对照：0-3:4 4-7:2 8-15:503 16-30:224 >30:0
print("\n  对照06报告: 0-3=4 / 4-7=2 / 8-15=503 / 16-30=224 / >30=0")
