# -*- coding: utf-8 -*-
import json, os, sqlite3, socket, datetime as dt

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SNAP = os.path.join(ZT, "nightcity", "data", "snapshot.json")
DB = os.path.join(ZT, "data", "ops.db")

snap = json.load(open(SNAP, encoding="utf-8"))
fresh = snap.get("freshness", {})
print("=== freshness.modules (before) ===")
for m in fresh.get("modules", []):
    print(m)
print("stale_count:", fresh.get("stale_count"))

con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("SELECT count(*), max(pub) FROM v37_inquiry")
print("\nDB before: count,max(pub) =", cur.fetchone())
cur.execute("SELECT count(*) FROM v37_inquiry WHERE status='进行中' AND deadline IS NOT NULL AND deadline!='' AND substr(deadline,1,10) < date('2026-12-15')")
print("进行中且 deadline<2026-12-15:", cur.fetchone()[0])
cur.execute("SELECT count(*) FROM v37_inquiry WHERE status='进行中'")
print("进行中总数:", cur.fetchone()[0])
con.close()

s = socket.socket()
try:
    s.connect(("127.0.0.1", 8899))
    print("\n8899: LISTENING")
except OSError as e:
    print("\n8899: NOT LISTENING", e)
finally:
    s.close()
