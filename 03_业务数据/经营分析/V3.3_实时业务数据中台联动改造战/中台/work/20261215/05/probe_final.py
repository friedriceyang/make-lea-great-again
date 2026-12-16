# -*- coding: utf-8 -*-
import json, os, sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")
DB = os.path.join(ZT, "data", "ops.db")

with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)
wc = data["web_collected"]

con = sqlite3.connect(DB)
cur = con.cursor()
cols = [r[1] for r in cur.execute("PRAGMA table_info(v37_inquiry)")]
rows = [dict(zip(cols, r)) for r in cur.execute("SELECT * FROM v37_inquiry")]

def row_text(r):
    return " ".join(str(v) for v in r.values() if v is not None)

kws = ["GZSR2026-G115", "P5200002026000G0G", "贵阳", "贵州省委", "延安", "昆明", "浙大一", "浙大", "民航", "商务部", "170.5585", "1705585"]
for kw in kws:
    hits = [r["inq_id"] + "|" + r["name"] for r in rows if kw in row_text(r)]
    print(f"KW {kw}: {hits}")

print("\n=== 21 条目 verify/expired 判定 ===")
for it in wc:
    print(f"{it['inq_id']:22s} verify={it.get('verify_state')!s:18s} expired={it.get('expired')} deadline={it.get('deadline')!s}")

# 各分区里 5 个目标单位
targets = ["民航", "商务部", "浙大", "昆明", "贵州省委"]
for sec in ("existing_filtered", "existing_valid", "existing_expired", "web_expired", "web_leads"):
    arr = data.get(sec, [])
    for t in targets:
        for x in arr:
            if t in json.dumps(x, ensure_ascii=False):
                print(f"[{sec}] {t} -> {x.get('inq_id')} {x.get('name')}")

con.close()
