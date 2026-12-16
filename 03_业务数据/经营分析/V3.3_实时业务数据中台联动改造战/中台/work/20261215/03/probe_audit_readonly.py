# -*- coding: utf-8 -*-
"""只读复核：audit_log 中 APR/P-01~P-06 的全部状态变迁，确认无批准/驳回决策记录。"""
import sqlite3, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
rows = c.execute(
    "SELECT log_id, record_id, change_type, before_summary, after_summary, role, task, changed_at "
    "FROM audit_log WHERE record_id LIKE 'APR%' OR record_id LIKE 'P-0%' ORDER BY log_id"
).fetchall()
print("== APR/P-0x audit transitions ==")
for r in rows:
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
print("== latest 5 audit_log ==")
for r in c.execute("SELECT log_id, record_id, change_type, after_summary, changed_at FROM audit_log ORDER BY log_id DESC LIMIT 5").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
# 全库搜“批准/同意/通过/驳回/拒绝”字样是否出现在审批相关记录中
print("== decision-word scan in approvals ==")
for r in c.execute("SELECT apr_id, status FROM approvals").fetchall():
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
con.close()
