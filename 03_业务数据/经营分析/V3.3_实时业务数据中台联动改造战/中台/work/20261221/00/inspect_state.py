# -*- coding: utf-8 -*-
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")

con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
print("== tables ==")
tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
print(tables)
for t in ["v37_inquiry", "v37_orders", "backend_monthly", "audit_log", "agent_tasks"]:
    if t in tables:
        print(t, con.execute(f"select count(*) from {t}").fetchone()[0])
print("v37_inquiry status", [tuple(r) for r in con.execute("select status,count(*) from v37_inquiry group by status")])
print("v37_inquiry src", [tuple(r) for r in con.execute("select src,count(*) from v37_inquiry group by src")])
print("web rows", [tuple(r) for r in con.execute("select status,count(*) from v37_inquiry where src='web核验' group by status")])
print("latest web", [tuple(r) for r in con.execute("select inq_id,pub,deadline,status from v37_inquiry where src='web核验' order by pub desc limit 8")])
print("orders max", tuple(con.execute("select max(order_date), count(*) from v37_orders").fetchone()))
print("monthly rows", [tuple(r) for r in con.execute("select * from backend_monthly order by id")])
print("audit latest", [tuple(r) for r in con.execute("select record_id,role,changed_at from audit_log order by changed_at desc limit 6")])
print("agent_tasks latest", [tuple(r) for r in con.execute("select task_id,role,status,created_at from agent_tasks order by created_at desc limit 8")])
con.close()

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
print("== snapshot meta ==", snap.get("meta"))
print("snapshot kpi keys", list((snap.get("kpi") or {}).keys()))
print("snapshot inq_caliber", snap.get("inq_caliber"))
print("snapshot feed count", len(snap.get("feed", [])))

p = os.path.join(DATA, "inquiry_collect_20261220.json")
doc = json.load(open(p, encoding="utf-8"))
print("== 12-20 collect ==", doc["meta"].get("generated_at"), doc["caliber"])
print("valid web deadlines:")
ws = sorted(doc["web_collected"], key=lambda x: x.get("deadline") or "9999")
for x in ws:
    print(x["inq_id"], "|", x.get("deadline"), "|", x.get("buyer"), "|", x.get("name")[:55])
print("expired count", len(doc["web_expired"]))
print("existing_valid", [(x["inq_id"], x.get("deadline"), x.get("name")) for x in doc["existing_valid"]])

fp = os.path.join(M, "nightcity", "data", "frontier.json")
fr = json.load(open(fp, encoding="utf-8"))
print("== frontier ==", type(fr).__name__, len(fr), "mtime", datetime.fromtimestamp(os.path.getmtime(fp)))
if isinstance(fr, list) and fr:
    print("latest", max(x.get("time", "") for x in fr))
    print("top", fr[0])