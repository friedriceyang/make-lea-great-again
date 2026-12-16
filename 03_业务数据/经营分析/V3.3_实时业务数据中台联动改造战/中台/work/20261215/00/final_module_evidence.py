import json, os, sqlite3, urllib.request
from pathlib import Path

ZT = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
out = {}

def mt(p):
    return __import__("datetime").datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")

for f in ["data/cust_inq_match_20261215.json", "data/customer_strategy_20261215.json",
          "data/delivery_risk_20261214.json", "nightcity/data/innov.json",
          "nightcity/data/xtrends.json", "nightcity/data/snapshot.json"]:
    p = ZT / f
    out[f] = {"exists": p.exists(), "size": p.stat().st_size if p.exists() else 0,
              "mtime": mt(p) if p.exists() else None}

con = sqlite3.connect((ZT / "data/ops.db").resolve().as_uri() + "?mode=ro", uri=True)
out["db"] = {
    "inquiry_rows": con.execute("select count(*) from v37_inquiry").fetchone()[0],
    "inquiry_max_pub": con.execute("select max(pub) from v37_inquiry").fetchone()[0],
    "expired_in_progress": con.execute("select count(*) from v37_inquiry where status='进行中' and substr(deadline,1,10)<'2026-12-15'").fetchone()[0],
    "orders_rows": con.execute("select count(*) from v37_orders").fetchone()[0],
    "orders_max_date": con.execute("select max(order_date) from v37_orders").fetchone()[0],
    "new_rows": con.execute("select inq_id,pub,deadline,remark from v37_inquiry where inq_id in ('WEB-20261214-004','WEB-20261214-002','WEB-20261214-005','WEB-20261215-001','WEB-20261215-002')").fetchall(),
}
con.close()

snap = json.load(open(ZT / "nightcity/data/snapshot.json", encoding="utf-8"))
out["freshness"] = snap.get("freshness")
out["innov"] = {"fetched_at": (snap.get("innov") or {}).get("fetched_at"), "items": len((snap.get("innov") or {}).get("items") or [])}
out["xtrends"] = {"fetched_at": (snap.get("xtrends") or {}).get("fetched_at"), "items": len((snap.get("xtrends") or {}).get("items") or [])}
out["strat_meta"] = (snap.get("strategy_meta") or {})
try:
    with urllib.request.urlopen("http://127.0.0.1:8899/", timeout=5) as r:
        out["http_8899"] = r.status
except Exception as e:
    out["http_8899"] = "ERR:%s" % str(e)[:60]

m = json.load(open(ZT / "data/cust_inq_match_20261215.json", encoding="utf-8"))
out["match"] = {"meta": m.get("meta"), "groups": len(m.get("matches") or {}), "caliber": {k: v for k, v in (m.get("caliber") or {}).items() if isinstance(v, (int, str, bool))}}
s = json.load(open(ZT / "data/customer_strategy_20261215.json", encoding="utf-8"))
out["strategy"] = {"meta": s.get("meta"), "customers": len(s.get("customers") or {})}

Path(ZT / "work/20261215/00/module_screen_evidence_20261215.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1, default=str)[:3000])