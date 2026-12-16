# -*- coding: utf-8 -*-
"""
03杨炒饼 · 2026-12-15 审批表只读核验脚本
- 以 mode=ro 打开 ops.db，不执行任何写操作（无 INSERT/UPDATE/DELETE/DDL）。
- 输出：表清单、审批/授权相关表 schema、approvals 全量行、APR-V2-001/002/003 与 P-01~P-06 命中行、字段缺失证据。
"""
import sqlite3, json, os, datetime, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

result = {
    "query_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "db_path": DB,
    "db_last_write": datetime.datetime.fromtimestamp(os.path.getmtime(DB)).strftime("%Y-%m-%d %H:%M:%S"),
    "db_size_bytes": os.path.getsize(DB),
    "open_mode": "sqlite3 URI mode=ro (read-only); 本脚本无任何写语句",
}

# 只读打开
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

# 1. 全部表
tables = [r[0] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
result["all_tables"] = tables

# 2. 审批/授权相关表名匹配
kw = ("approv", "author", "auth", "perm", "grant", "consent", "scope", "policy", "token")
rel = [t for t in tables if any(k in t.lower() for k in kw)]
result["approval_related_tables"] = rel

def schema_of(table):
    cols = cur.execute(f"PRAGMA table_info({table})").fetchall()
    return [{"cid": c[0], "name": c[1], "type": c[2], "notnull": c[3],
             "default": c[4], "pk": c[5]} for c in cols]

result["schemas"] = {t: schema_of(t) for t in rel}

# 3. approvals 全量行（若存在）
def rows_as_dicts(table):
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info({table})").fetchall()]
    out = []
    for r in cur.execute(f"SELECT * FROM {table}").fetchall():
        out.append({c: r[c] for c in cols})
    return cols, out

if "approvals" in tables:
    ap_cols, ap_rows = rows_as_dicts("approvals")
    result["approvals_column_names"] = ap_cols
    result["approvals_row_count"] = len(ap_rows)
    result["approvals_all_rows"] = ap_rows

    # 目标 ID 提取：APR-V2-001/002/003, P-01~P-06
    targets = ["APR-V2-001", "APR-V2-002", "APR-V2-003",
               "P-01", "P-02", "P-03", "P-04", "P-05", "P-06"]
    hits = {t: [] for t in targets}
    missing_targets = []
    for row in ap_rows:
        blob = json.dumps(row, ensure_ascii=False, default=str)
        for t in targets:
            if re.search(re.escape(t), blob):
                hits[t].append(row)
    result["approval_target_hits"] = hits

    # 缺失字段证据：decided_at / scope / expires_at 及常见授权字段
    probe_cols = ["decided_at", "scope", "expires_at", "approved_at", "approver",
                  "decision", "status", "amount", "customer", "channel", "product",
                  "valid_from", "valid_to", "limit_amount"]
    result["approval_column_probe"] = {
        c: {"exists": c in ap_cols, "in_schema": c in [x["name"] for x in result["schemas"].get("approvals", [])]}
        for c in probe_cols
    }
else:
    result["approvals_column_names"] = None
    result["approvals_row_count"] = None
    result["note"] = "approvals 表不存在"

# 4. 兜底：在所有文本表中搜 APR-V2 与 P-01 字样，防止审批记录落到别的表
fallback = {}
for t in tables:
    try:
        cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})").fetchall()]
        text_cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})").fetchall()
                     if c[2] and ("CHAR" in c[2].upper() or "TEXT" in c[2].upper() or c[2] == "")]
        if not text_cols:
            continue
        for r in cur.execute(f"SELECT * FROM {t}").fetchall():
            blob = " ".join(str(r[c]) for c in text_cols if r[c] is not None)
            if re.search(r"APR-V2|^\s*P-0[1-6]\b", blob):
                fallback.setdefault(t, []).append({"row": {c: r[c] for c in cols}})
    except Exception as e:
        fallback.setdefault(t, [{"error": str(e)}])
result["fallback_text_search"] = fallback

con.close()

OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\03\approval_evidence_20261215.json"
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2, default=str)

# 控制台摘要
print("== tables ==")
print(", ".join(tables))
print("== approval-related ==")
print(", ".join(rel))
print("== approvals rows ==", result.get("approvals_row_count"))
if result.get("approvals_all_rows"):
    for r in result["approvals_all_rows"]:
        print(json.dumps(r, ensure_ascii=False, default=str))
print("== column probe ==")
print(json.dumps(result.get("approval_column_probe"), ensure_ascii=False, indent=2))
print("OUT:", OUT)
