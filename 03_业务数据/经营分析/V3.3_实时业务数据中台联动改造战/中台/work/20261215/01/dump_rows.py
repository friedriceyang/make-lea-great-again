# -*- coding: utf-8 -*-
# 只读：导出重庆工商/重庆理工三行完整字段，并对两条重庆理工做字段级 diff。
import sqlite3, json, sys, os, difflib

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
OUT = os.path.join(ZT, "work", "20261215", "01", "db_rows_readonly.json")

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

rows = cur.execute(
    "SELECT * FROM v37_inquiry WHERE buyer LIKE '%重庆%' AND (name LIKE '%复印纸%' OR name LIKE '%重庆理工%' OR name LIKE '%重庆工商%')"
).fetchall()
data = [dict(r) for r in rows]
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

for d in data:
    print("=" * 80)
    print(json.dumps(d, ensure_ascii=False, indent=2))

# 字段级 diff：两条重庆理工
lig = [d for d in data if d["buyer"] == "重庆理工大学"]
if len(lig) == 2:
    a, b = lig[0], lig[1]
    print("\n\n#### DIFF 重庆理工两条（按字段）")
    keys = sorted(set(a) | set(b))
    for k in keys:
        va, vb = a.get(k), b.get(k)
        same = (va == vb)
        print(f"- {k}: {'相同' if same else '不同'}")
        if not same:
            print(f"    [{a['inq_id']}] = {json.dumps(va, ensure_ascii=False)}")
            print(f"    [{b['inq_id']}] = {json.dumps(vb, ensure_ascii=False)}")
    # remark 行级 diff
    ra, rb = (a["remark"] or "").splitlines(), (b["remark"] or "").splitlines()
    print("\nremark 行级 diff:")
    for line in difflib.unified_diff(ra, rb, lineterm="", n=1):
        print(line)

con.close()
print("\nWROTE:", OUT)
