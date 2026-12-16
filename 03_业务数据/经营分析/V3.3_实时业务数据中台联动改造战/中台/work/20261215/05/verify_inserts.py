# -*- coding: utf-8 -*-
import sqlite3, os, json
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
con = sqlite3.connect(DB)
cur = con.cursor()

new_ids = ["WEB-20261214-004", "WEB-20261214-002", "WEB-20261214-005",
           "WEB-20261215-001", "WEB-20261215-002"]
for iid in new_ids:
    cur.execute("SELECT inq_id,name,buyer,province,city,pub,deadline,days_left,src,budget,"
                "address,contact,phone,remark,paper_flag,paper_kind,cat_key,status FROM v37_inquiry WHERE inq_id=?", (iid,))
    r = cur.fetchone()
    print("="*100)
    if not r:
        print("MISSING:", iid); continue
    cols = ["inq_id","name","buyer","province","city","pub","deadline","days_left","src","budget",
            "address","contact","phone","remark","paper_flag","paper_kind","cat_key","status"]
    for c, v in zip(cols, r):
        print(f"  {c} = {v!r}")

print("\n=== 既有行未被改动核对（驻马店/国科大/重庆理工） ===")
for k in ("WEB-20261214-001", "WEB-20261210-001", "WEB-20261214-003", "WEB-20261210-003", "WEB-20261210-002"):
    cur.execute("SELECT inq_id,name,pub,deadline,budget,status FROM v37_inquiry WHERE inq_id=?", (k,))
    print(cur.fetchone())

print("\n=== 隐私字段检查：新增 5 行 contact/phone 必须为空 ===")
cur.execute("SELECT inq_id,contact,phone FROM v37_inquiry WHERE inq_id IN (%s)" % ",".join("?"*len(new_ids)), new_ids)
for r in cur.fetchall():
    print(r, "OK" if not r[1] and not r[2] else "!! 非空")

print("\n=== 准入措辞检查：新增行 remark 不得含「可投」「已符合资质」作为结论 ===")
for iid in new_ids:
    cur.execute("SELECT remark FROM v37_inquiry WHERE inq_id=?", (iid,))
    rm = cur.fetchone()[0]
    bad = [w for w in ("可投", "已符合资质") if w in rm]
    print(iid, "flag=", bad)

print("\n=== 审计行 ===")
for r in cur.execute("SELECT record_id,table_name,change_type,role,task,after_summary FROM audit_log WHERE record_id LIKE 'BF-05-20261215%' ORDER BY record_id"):
    print(r)

con.close()
