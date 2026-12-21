# -*- coding: utf-8 -*-
import json, os, sqlite3
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
db = os.path.join(ZT, "data", "ops.db")
con = sqlite3.connect("file:" + db + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute("""
SELECT order_date, source, COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM (
  SELECT order_code, order_date, source, amount,
         ROW_NUMBER() OVER (PARTITION BY order_code ORDER BY order_date) rn
  FROM v37_orders WHERE period='2026-12'
) WHERE rn=1 GROUP BY order_date, source ORDER BY order_date, source
""").fetchall()
days = {}
for r in rows:
    d = days.setdefault(r["order_date"], {"cnt": 0, "amt": 0.0, "sources": {}})
    d["cnt"] += r["cnt"]; d["amt"] = round(d["amt"] + r["amt"], 2)
    d["sources"][r["source"]] = {"cnt": r["cnt"], "amt": r["amt"]}
diff = json.load(open(os.path.join(ZT, "work", "20261221", "17", "backfill_diff_20261221_1714.json"), encoding="utf-8"))
out = {"days": days, "inserted": diff.get("inserted", []), "inserted_count": diff.get("inserted_count"),
       "new_amount_sum": diff.get("new_amount_sum"), "by_date": diff.get("by_date")}
print(json.dumps(out, ensure_ascii=False, indent=1))