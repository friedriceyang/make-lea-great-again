# -*- coding: utf-8 -*-
# 只读快照：为后续 92 单在途状态复核留基线。绝不写 ops.db。
import sqlite3, json, os, datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

out = {"captured_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

# 1) 表清单与 v37_orders 列
out["tables"] = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
cols = [r[1] for r in cur.execute("PRAGMA table_info(v37_orders)")]
out["v37_columns"] = cols

# 2) 订单日期覆盖
row = cur.execute("SELECT MIN(order_date) mn, MAX(order_date) mx, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12'").fetchone()
out["dec_summary"] = dict(row)

# 3) 状态分布
out["status_dist"] = [dict(r) for r in cur.execute(
    "SELECT status, COUNT(*) c, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' GROUP BY status ORDER BY amt DESC")]

# 4) 在途基线（与 12-14 风险清单口径一致：非完成/非取消）
intransit = [dict(r) for r in cur.execute(
    "SELECT order_code,source,customer_name,order_date,amount,proj,status,status_code,address,contact,phone "
    "FROM v37_orders WHERE period='2026-12' AND status NOT IN ('完成','已取消') ORDER BY amount DESC")]
out["intransit_baseline_cnt"] = len(intransit)
out["intransit_baseline_amt"] = round(sum(float(x["amount"] or 0) for x in intransit), 2)

# 5) 12-11 当日基线（供复核 92 单之外的当日新增）
d11 = [dict(r) for r in cur.execute(
    "SELECT order_code,source,customer_name,order_date,amount,proj,status FROM v37_orders WHERE order_date='2026-12-11' ORDER BY amount DESC")]
out["d11_cnt"] = len(d11)
out["d11_amt"] = round(sum(float(x["amount"] or 0) for x in d11), 2)

con.close()

os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "db_baseline_ref_20261215.json"), "w", encoding="utf-8") as f:
    json.dump({"summary": out, "intransit": intransit, "d11": d11}, f, ensure_ascii=False, indent=2)

print(json.dumps({k: v for k, v in out.items() if k not in ("intransit", "d11")}, ensure_ascii=False, indent=2))
