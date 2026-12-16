# -*- coding: utf-8 -*-
import json, os, sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")
DB = os.path.join(ZT, "data", "ops.db")

with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)

for sec in ("existing_filtered", "existing_valid", "existing_expired", "web_expired", "web_leads"):
    arr = data.get(sec, [])
    print(f"{sec}: {len(arr)}")

# search whole json text for keywords
text = json.dumps(data, ensure_ascii=False)
for kw in ("贵州", "省委办公厅", "中国科学院大学", "国科大", "昆明", "延安", "浙大", "民航", "商务部"):
    print(kw, "count:", text.count(kw))

con = sqlite3.connect(DB)
cur = con.cursor()
print("\n=== DB rows matching 贵州/科学院/省委 ===")
for r in cur.execute("SELECT inq_id,name,pub,deadline,status,budget FROM v37_inquiry WHERE name LIKE '%贵州%' OR name LIKE '%科学院%' OR name LIKE '%省委%'"):
    print(r)

# check ids already used in DB
ids = [r[0] for r in cur.execute("SELECT inq_id FROM v37_inquiry WHERE inq_id LIKE 'WEB-20261214%' OR inq_id LIKE 'WEB-20261215%'")]
print("\nDB 1214/1215 ids:", ids)
for cand in ("WEB-20261214-004", "WEB-20261214-005", "WEB-20261215-003"):
    cur.execute("SELECT 1 FROM v37_inquiry WHERE inq_id=?", (cand,))
    print(cand, "exists:", cur.fetchone() is not None)

con.close()
