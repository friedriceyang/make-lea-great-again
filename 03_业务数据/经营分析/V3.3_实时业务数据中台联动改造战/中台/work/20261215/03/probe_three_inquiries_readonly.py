# -*- coding: utf-8 -*-
"""只读：提取三条临近节点标讯全字段，供策略草稿核对，不写库。"""
import sqlite3, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
cols = [r[1] for r in c.execute("PRAGMA table_info(v37_inquiry)").fetchall()]
print("v37_inquiry columns:", cols)
rows = c.execute(
    "SELECT * FROM v37_inquiry WHERE buyer LIKE '%重庆工商%' OR buyer LIKE '%重庆理工%' OR inq_id IN "
    "(SELECT inq_id FROM v37_inquiry WHERE remark LIKE '%FP26121110126820%' OR remark LIKE '%835944%')"
).fetchall()
for r in rows:
    print(json.dumps(dict(r), ensure_ascii=False, default=str))
# 民航局在库内是否有行
n = c.execute("SELECT count(*) FROM v37_inquiry WHERE remark LIKE '%民航%' OR name LIKE '%民航%'").fetchone()[0]
print("民航相关库内行数:", n)
con.close()
