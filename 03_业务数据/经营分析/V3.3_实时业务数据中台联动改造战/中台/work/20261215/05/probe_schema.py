# -*- coding: utf-8 -*-
import sqlite3, json, os, sys

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
COL = os.path.join(ZT, "data", "inquiry_collect_20261215.json")

con = sqlite3.connect(DB)
cur = con.cursor()

print("=== tables ===")
for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(r[0])

print("\n=== v37_inquiry schema ===")
for r in cur.execute("PRAGMA table_info(v37_inquiry)"):
    print(r)

print("\n=== v37_inquiry sample row ===")
cur.execute("SELECT * FROM v37_inquiry ORDER BY pub DESC LIMIT 1")
cols = [d[0] for d in cur.description]
row = cur.fetchone()
for c, v in zip(cols, row):
    print(f"  {c} = {v!r}")

cur.execute("SELECT count(*), max(pub) FROM v37_inquiry")
print("\nCOUNT/MAX:", cur.fetchone())

print("\n=== audit_log schema ===")
for r in cur.execute("PRAGMA table_info(audit_log)"):
    print(r)
print("--- audit_log last 3 ---")
for r in cur.execute("SELECT * FROM audit_log ORDER BY rowid DESC LIMIT 3"):
    print(r)

con.close()

print("\n=== collect JSON top-level ===")
with open(COL, "r", encoding="utf-8") as f:
    data = json.load(f)
print("keys:", list(data.keys()))
meta = data.get("meta", {})
print("meta:", json.dumps(meta, ensure_ascii=False, indent=1))
wc = data.get("web_collected", [])
print("web_collected len:", len(wc))
if wc:
    print("first item keys:", list(wc[0].keys()))
