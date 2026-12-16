# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-15 写库前只读探查：schema/触发器/索引/inq_id 引用/基线计数/重复行。
只读连接（mode=ro），不写 ops.db。"""
import datetime as dt
import json
import os
import sqlite3
import io

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
COLLECT = os.path.join(BASE, "data", "inquiry_collect_20261215.json")
PUB = os.path.join(BASE, "data", "public_bid_ledger_20261215.json")
KEEP = "WEB-20261210-002"
DROP = "WEB-20261214-002"
BASELINE = dt.date(2026, 12, 15)

con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

print("=== 1. 所有表 ===")
tables = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
for t in tables:
    print(" ", t)

print("\n=== 2. 触发器 ===")
trigs = con.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger'").fetchall()
if not trigs:
    print("  无触发器")
for r in trigs:
    print(" ", r["name"], "->", r["tbl_name"])
    print("   ", (r["sql"] or "")[:300])

print("\n=== 3. 索引 ===")
idx = con.execute("SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' ORDER BY tbl_name").fetchall()
for r in idx:
    print(" ", r["name"], "->", r["tbl_name"])
    print("   ", (r["sql"] or "自动索引")[:200])

print("\n=== 4. 含 inq_id 列的表（潜在引用） ===")
inq_refs = {}
for t in tables:
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    if any("inq" in c.lower() for c in cols):
        inq_refs[t] = cols
        print(" ", t, "->", [c for c in cols if "inq" in c.lower()])

print("\n=== 5. v37_inquiry 基线计数（基准日 2026-12-15） ===")
total = con.execute("SELECT COUNT(*) c FROM v37_inquiry").fetchone()["c"]
web = con.execute("SELECT COUNT(*) c FROM v37_inquiry WHERE inq_id LIKE 'WEB-%'").fetchone()["c"]
crcc = con.execute("SELECT COUNT(*) c FROM v37_inquiry WHERE src='crcc'").fetchone()["c"]
print(f"  total={total}  WEB={web}  crcc={crcc}")

def parse_date(dl):
    if not dl:
        return None
    s = str(dl).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None

rows = con.execute("SELECT inq_id, deadline, status, src, budget FROM v37_inquiry").fetchall()
expired = future = unparsed = 0
for r in rows:
    d = parse_date(r["deadline"])
    if d is None:
        unparsed += 1
    elif dt.datetime(d.year, d.month, d.day, d.hour, d.minute, d.second) < dt.datetime.combine(BASELINE, dt.time.min):
        expired += 1
    else:
        future += 1
print(f"  可解析过期={expired}  未到期={future}  不可解析={unparsed}")

print("\n=== 6. 两张重复行完整字段 ===")
for iid in (KEEP, DROP):
    r = con.execute("SELECT * FROM v37_inquiry WHERE inq_id=?", (iid,)).fetchone()
    print(f"  --- {iid}")
    if r is None:
        print("    不存在")
        continue
    for k in r.keys():
        print(f"    {k} = {r[k]!r}")

print("\n=== 7. 子表/其它表对两个 inq_id 的引用 ===")
for t, cols in inq_refs.items():
    if t == "v37_inquiry":
        continue
    for c in cols:
        if "inq" in c.lower():
            for iid in (KEEP, DROP):
                try:
                    n = con.execute(f"SELECT COUNT(*) c FROM {t} WHERE {c}=?", (iid,)).fetchone()["c"]
                    if n:
                        print(f"  引用: {t}.{c} = {iid} -> {n} 行")
                except sqlite3.Error as e:
                    print(f"  查询失败 {t}.{c}: {e}")

print("\n=== 8. v37_match 全表概览 ===")
try:
    n = con.execute("SELECT COUNT(*) c FROM v37_match").fetchone()["c"]
    print("  v37_match 行数 =", n)
    for iid in (KEEP, DROP):
        m = con.execute("SELECT * FROM v37_match WHERE inq_id=?", (iid,)).fetchall()
        print(f"  {iid}: {len(m)} 条匹配")
except sqlite3.Error as e:
    print("  v37_match 查询失败:", e)

print("\n=== 9. collect JSON 中两条重复编号出现情况 ===")
if os.path.isfile(COLLECT):
    d = json.load(io.open(COLLECT, encoding="utf-8"))
    for sec in ("existing_filtered", "existing_valid", "existing_expired",
                "web_collected", "web_expired", "web_leads"):
        for q in d.get(sec, []):
            if q.get("inq_id") in (KEEP, DROP):
                print(f"  [{sec}] {q.get('inq_id')} | {q.get('buyer')} | {q.get('deadline')}")
else:
    print("  无 collect 文件")

print("\n=== 10. public_bid_ledger 概览 ===")
if os.path.isfile(PUB):
    p = json.load(io.open(PUB, encoding="utf-8"))
    print("  keys:", list(p.keys()))
    for k, v in p.items():
        if isinstance(v, list):
            print(f"  {k}: {len(v)} 条")
con.close()
