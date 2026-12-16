# -*- coding: utf-8 -*-
import os, json, io, datetime as dt
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
TODAY = "2026-12-15"

cards = [
    ("00杨炒饭", r"work\20261215\00\调度证据_20261215.md"),
    ("01杨炒面", r"work\20261215\01\临近节点核验_20261215.md"),
    ("02杨炒粉", r"work\20261215\02\客户画像与风险初稿_20261215.md"),
    ("03杨炒饼", r"work\20261215\03\授权与切入草稿_20261215.md"),
    ("04杨炒蛋", r"work\20261215\04\订单取数_20261215.md"),
    ("06杨炒勺", r"work\20261215\06\经营复算_20261215.md"),
]
print("=== 六岗产物核对 ===")
for role, rel in cards:
    p = os.path.join(BASE, rel)
    if not os.path.isfile(p):
        print("MISSING", role, rel); continue
    st = os.stat(p)
    mt = dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    head = io.open(p, encoding="utf-8", errors="ignore").readline().strip()[:60]
    ok_date = mt.startswith(TODAY)
    print(f"{'OK ' if st.st_size>0 and ok_date else 'WARN'} {role} | {st.st_size}B | mtime={mt} | {os.path.basename(rel)} | {head}")

print("\n=== inquiry_collect_20261215.json 元信息 ===")
cp = os.path.join(BASE, "data", "inquiry_collect_20261215.json")
d = json.load(io.open(cp, encoding="utf-8"))
print("顶层 keys:", list(d.keys()))
meta = d.get("meta", {})
print("meta:", json.dumps(meta, ensure_ascii=False, indent=2))
for k in ("dedup_removed_today", "dedup_removed", "removed", "removed_today"):
    if k in d:
        print(f"字段 {k}:", json.dumps(d[k], ensure_ascii=False)[:500])
    if isinstance(meta, dict) and k in meta:
        print(f"meta.{k}:", json.dumps(meta[k], ensure_ascii=False)[:500])
for sec in ("existing_filtered", "existing_valid", "existing_expired", "web_collected", "web_expired", "web_leads"):
    v = d.get(sec)
    if isinstance(v, list):
        print(f"  {sec}: {len(v)} 条")
