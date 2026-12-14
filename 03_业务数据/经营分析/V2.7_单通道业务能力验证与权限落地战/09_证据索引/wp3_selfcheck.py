# -*- coding: utf-8 -*-
"""V2.7 WP3 交付物自检（Python 3.13 仅标准库）。

校验：文件齐备、CSV BOM、行数 8、编号连续、申请状态枚举合法、
无虚构审批人/批复日期/凭证号、跨表编号一致、基线哈希 0 变更。
输出：09_证据索引\\wp3_selfcheck.json
"""
import csv, io, json, os, re, hashlib, datetime, sys

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V27 = os.path.join(BASE, "V2.7_单通道业务能力验证与权限落地战")
OUT = os.path.join(V27, "03_数据授权申请")
IDX = os.path.join(V27, "09_证据索引")

FILES = ["A_最小权限申请任务清单.csv", "B_申请状态回执.csv",
         "C_权限申请阻断报告.md", "D_下一步授权申请任务.csv"]
CSV_FILES = ["A_最小权限申请任务清单.csv", "B_申请状态回执.csv", "D_下一步授权申请任务.csv"]

LEGAL_STATUS = {"待申请", "待审批", "待授权", "阻断", "不适用"}
FORBIDDEN_STATUS = {"已授权"}

result = {"check_at": datetime.datetime.now().isoformat(timespec="seconds"),
          "campaign": "V2.7", "wp": "WP3", "checks": [], "errors": [], "warnings": []}

def ok(name, passed, detail=""):
    result["checks"].append({"item": name, "passed": bool(passed), "detail": detail})
    if not passed:
        result["errors"].append("%s: %s" % (name, detail))

# 1. 文件齐备与 BOM
for fn in FILES:
    fp = os.path.join(OUT, fn)
    exists = os.path.exists(fp)
    ok("file_exists:" + fn, exists)
for fn in CSV_FILES:
    fp = os.path.join(OUT, fn)
    if os.path.exists(fn) and os.path.exists(fp):
        with io.open(fp, "rb") as f:
            head = f.read(3)
        ok("bom:" + fn, head == b"\xef\xbb\xbf", "BOM=%r" % (head,))

def read_csv(fn):
    fp = os.path.join(OUT, fn)
    with io.open(fp, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

A = read_csv("A_最小权限申请任务清单.csv")
B = read_csv("B_申请状态回执.csv")
D = read_csv("D_下一步授权申请任务.csv")

# 2. 行数 = 8
ok("A_rows_eq_8", len(A) == 8, "rows=%d" % len(A))
ok("B_rows_eq_8", len(B) == 8, "rows=%d" % len(B))
ok("D_rows_eq_8", len(D) == 8, "rows=%d" % len(D))

# 3. 编号连续
a_codes = [r["申请编号"] for r in A]
exp_a = ["REQ-V27-%03d" % i for i in range(1, 9)]
ok("A_numbering_continuous", a_codes == exp_a, ",".join(a_codes))

b_codes = [r["申请编号"] for r in B]
ok("B_numbering_match_A", b_codes == exp_a, ",".join(b_codes))

rec_codes = [r["回执编号"] for r in B]
exp_rec = ["REC-V27-%03d" % i for i in range(1, 9)]
ok("B_receipt_numbering_continuous", rec_codes == exp_rec, ",".join(rec_codes))

d_codes = [r["申请编号"] for r in D]
ok("D_numbering_match_A", sorted(d_codes) == sorted(exp_a), ",".join(d_codes))
d_order = [r["申请次序"] for r in D]
ok("D_order_continuous", d_order == [str(i) for i in range(1, 9)], ",".join(d_order))

# 4. 申请状态枚举合法，无「已授权」
bad_status = [(r["申请编号"], r["申请状态"]) for r in A
              if r["申请状态"] not in LEGAL_STATUS or r["申请状态"] in FORBIDDEN_STATUS]
ok("status_enum_legal", not bad_status, str(bad_status))
bad_b = [(r["回执编号"], r["申请状态"]) for r in B if r["申请状态"] not in LEGAL_STATUS]
ok("B_status_enum_legal", not bad_b, str(bad_b))

# 5. 无虚构审批人：审批人必须以「待指定」开头
bad_approver = [(r["申请编号"], r["审批人"]) for r in A if not r["审批人"].startswith("待指定")]
ok("approver_pending_only", not bad_approver, str(bad_approver))

# 6. 无虚构批复日期（YYYY-MM-DD）、无凭证号/已批复表述
date_pat = re.compile(r"\d{4}-\d{2}-\d{2}")
voucher_pat = re.compile(r"(已批复|批复文号|授权凭证号|凭证号[:：]\s*\S+|授权编号[:：]\s*[A-Z0-9-]{6,})")
fabrication = []
for r in A:
    for col, val in r.items():
        if date_pat.search(val):
            fabrication.append((r["申请编号"], col, "日期", val))
        if voucher_pat.search(val):
            fabrication.append((r["申请编号"], col, "凭证/批复", val))
for r in B:
    for col, val in r.items():
        if date_pat.search(val):
            fabrication.append((r["回执编号"], col, "日期", val))
for r in D:
    for col, val in r.items():
        if date_pat.search(val):
            fabrication.append((r["申请编号"], col, "日期", val))
ok("no_fabricated_date_or_voucher", not fabrication, str(fabrication))

# 7. 历史追溯映射合法：PER-V26-001~008 一一对应
perm_map = {r["申请编号"]: re.search(r"PER-V26-\d{3}", r["历史追溯映射"]).group(0) for r in A}
expect_perm = {code: "PER-V26-%03d" % i for i, code in enumerate(exp_a, start=1)}
ok("traceability_perm_mapping", perm_map == expect_perm, str(perm_map))

# 8. 继承现状分布与阻断清单
inherit = {r["申请编号"]: r["继承权限现状"] for r in B}
ok("inherit_two_blocked", inherit["REQ-V27-001"] == "阻断" and inherit["REQ-V27-002"] == "阻断",
   str(inherit))

# 9. C 报告覆盖 8 项编号
c_fp = os.path.join(OUT, "C_权限申请阻断报告.md")
c_text = io.open(c_fp, "r", encoding="utf-8").read() if os.path.exists(c_fp) else ""
missing_in_c = [c for c in exp_a if c not in c_text]
ok("C_covers_all_reqs", not missing_in_c, str(missing_in_c))

# 10. 基线哈希 0 变更
snap_fp = os.path.join(IDX, "baseline_hash_snapshot.json")
bad = []
if os.path.exists(snap_fp):
    with io.open(snap_fp, "r", encoding="utf-8") as f:
        snap = json.load(f)
    for rel, expect in snap.get("files", {}).items():
        fp = os.path.join(BASE, rel)
        if not os.path.exists(fp):
            bad.append((rel, "missing"))
            continue
        h = hashlib.sha256(io.open(fp, "rb").read()).hexdigest()
        if h != expect:
            bad.append((rel, "hash_changed"))
    ok("baseline_hash_unchanged", not bad, "changed=%s" % str(bad[:5]))
else:
    result["warnings"].append("baseline_hash_snapshot.json 不存在，跳过基线哈希校验")

# 11. 回执摘要：路径、行数、状态分布、阻断清单
status_dist = {}
for r in A:
    status_dist[r["申请状态"]] = status_dist.get(r["申请状态"], 0) + 1
inherit_dist = {}
for v in inherit.values():
    inherit_dist[v] = inherit_dist.get(v, 0) + 1

result["receipt"] = {
    "paths": {
        "A": os.path.relpath(os.path.join(OUT, "A_最小权限申请任务清单.csv"), V27),
        "B": os.path.relpath(os.path.join(OUT, "B_申请状态回执.csv"), V27),
        "C": os.path.relpath(c_fp, V27),
        "D": os.path.relpath(os.path.join(OUT, "D_下一步授权申请任务.csv"), V27),
    },
    "row_counts": {"A": len(A), "B": len(B), "D": len(D)},
    "status_distribution": status_dist,
    "inherit_distribution": inherit_dist,
    "blocker_list": [c for c, v in inherit.items() if v == "阻断"],
}

result["summary"] = {
    "A_rows": len(A), "B_rows": len(B), "D_rows": len(D),
    "status_distribution": status_dist,
    "inherit_distribution": inherit_dist,
    "blocker_list": result["receipt"]["blocker_list"],
    "passed": len(result["checks"]),
    "failed": len(result["errors"]),
}

out = os.path.join(IDX, "wp3_selfcheck.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print(json.dumps(result["summary"], ensure_ascii=False))
if result["errors"]:
    print("ERRORS:")
    for e in result["errors"]:
        print(" -", e)
    sys.exit(1)
print("selfcheck OK ->", out)
