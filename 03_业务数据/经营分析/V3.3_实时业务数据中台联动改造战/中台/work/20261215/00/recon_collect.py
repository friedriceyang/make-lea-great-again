import json, sqlite3
from pathlib import Path

zt = Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
doc = json.load(open(zt / "data" / "inquiry_collect_20261215.json", encoding="utf-8"))
print("keys", list(doc.keys()))
print("caliber", json.dumps(doc.get("caliber", {}), ensure_ascii=False)[:600])
web = doc.get("web_collected", []) or []
print("web_collected", len(web))
for it in web:
    print("  ", it.get("inq_id"), it.get("pub"), it.get("deadline"), it.get("verify_state"), (it.get("name") or "")[:28], it.get("expired"))
con = sqlite3.connect((zt / "data" / "ops.db").resolve().as_uri() + "?mode=ro", uri=True)
print("db max_pub", con.execute("select max(pub), count(*) from v37_inquiry").fetchone())
ids = [it.get("inq_id") for it in web]
q = "select inq_id, pub from v37_inquiry where inq_id in (%s)" % ",".join("?" * len(ids))
print("in db:", con.execute(q, ids).fetchall())
con.close()