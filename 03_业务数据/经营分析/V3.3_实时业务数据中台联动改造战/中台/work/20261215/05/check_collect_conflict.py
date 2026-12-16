# -*- coding: utf-8 -*-
import os, json, io, sqlite3
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")

c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== DB 内 001/002 与相关采购单位 ===")
for iid in ("WEB-20261214-001", "WEB-20261214-002", "WEB-20261210-002"):
    r = c.execute("SELECT inq_id,buyer,deadline,status FROM v37_inquiry WHERE inq_id=?", (iid,)).fetchone()
    print(" ", iid, dict(r) if r else "不存在")
for kw in ("驻马店", "重庆理工", "浙江"):
    rows = c.execute("SELECT inq_id,buyer,deadline,status FROM v37_inquiry WHERE buyer LIKE ?", ("%"+kw+"%",)).fetchall()
    print("  buyer~%s:" % kw, [dict(x) for x in rows])
c.close()

d = json.load(io.open(os.path.join(BASE, "data", "inquiry_collect_20261215.json"), encoding="utf-8"))
print("\n=== collect 内 001/002/重庆理工/驻马店 条目 ===")
for sec in ("existing_filtered", "existing_valid", "existing_expired", "web_collected", "web_expired", "web_leads"):
    for q in d.get(sec, []):
        txt = json.dumps(q, ensure_ascii=False)
        if any(x in txt for x in ("WEB-20261214-001", "WEB-20261214-002", "重庆理工", "驻马店", "浙江")):
            print(f"  [{sec}] {q.get('inq_id')} | {q.get('buyer')} | {q.get('deadline')} | {q.get('name','')[:30]}")

# build_nightcity 是否读取 dedup_removed_today
bn = io.open(os.path.join(BASE, "scripts", "build_nightcity.py"), encoding="utf-8").read()
print("\nbuild_nightcity 引用 dedup_removed_today:", "dedup_removed_today" in bn)
print("build_nightcity 引用 dedup_removed:", "dedup_removed" in bn)
