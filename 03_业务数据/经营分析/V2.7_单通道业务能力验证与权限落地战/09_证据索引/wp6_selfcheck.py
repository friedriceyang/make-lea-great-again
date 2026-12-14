# -*- coding: utf-8 -*-
"""V2.7 WP6 内部业务准备闭环测试 · 交付物自检（Python 3.13 仅标准库，禁 pandas）。

校验：文件齐备、CSV BOM、行数、编号连续（TASK/CHK/REC/BLK）、枚举合法、
外键溯源一致、虚构扫描零命中、基线哈希 0 变更。
输出：09_证据索引\\wp6_selfcheck.json
"""
import csv, io, json, os, re, hashlib, datetime, sys
from collections import Counter

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V27 = os.path.join(BASE, "V2.7_单通道业务能力验证与权限落地战")
OUT = os.path.join(V27, "06_内部业务准备闭环")
IDX = os.path.join(V27, "09_证据索引")

FILES = ["A_内部业务准备任务.csv", "B_三闸门复核记录.csv", "C_任务回填记录.csv",
         "D_内部闭环测试报告.md", "E_下一阶段放行条件.md"]
CSV_FILES = ["A_内部业务准备任务.csv", "B_三闸门复核记录.csv", "C_任务回填记录.csv"]

LEGAL_CONCL = {"满足", "不满足", "待核验", "待审批", "不适用"}
LEGAL_TASK_STATUS = {"未开始", "准备中", "待核验", "待审批", "已授权", "执行中",
                     "待回填", "已完成", "阻断", "已取消"}
EXPECT_DIST = {"满足": 1, "不满足": 2, "待核验": 13, "待审批": 7, "不适用": 1}

result = {"check_at": datetime.datetime.now().isoformat(timespec="seconds"),
          "campaign": "V2.7", "wp": "WP6", "checks": [], "errors": [], "warnings": []}

def ok(name, passed, detail=""):
    result["checks"].append({"item": name, "passed": bool(passed), "detail": detail})
    if not passed:
        result["errors"].append("%s: %s" % (name, detail))

# 1. 文件齐备与 BOM
for fn in FILES:
    ok("file_exists:" + fn, os.path.exists(os.path.join(OUT, fn)))
for fn in CSV_FILES:
    fp = os.path.join(OUT, fn)
    if os.path.exists(fp):
        with io.open(fp, "rb") as f:
            head = f.read(3)
        ok("bom:" + fn, head == b"\xef\xbb\xbf", "BOM=%r" % (head,))

def read_csv(fn):
    with io.open(os.path.join(OUT, fn), "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

A = read_csv("A_内部业务准备任务.csv")
B = read_csv("B_三闸门复核记录.csv")
C = read_csv("C_任务回填记录.csv")

# 2. 行数
ok("A_rows_eq_1", len(A) == 1, "rows=%d" % len(A))
ok("B_rows_eq_24", len(B) == 24, "rows=%d" % len(B))
ok("C_rows_eq_8", len(C) == 8, "rows=%d" % len(C))

# 3. 编号连续
a_code = A[0]["任务编号"] if A else ""
ok("A_task_code", a_code == "TASK-V27-001", a_code)

b_codes = [r["检查编号"] for r in B]
exp_b = ["CHK-V27-%02d" % i for i in range(1, 25)]
ok("B_numbering_continuous", b_codes == exp_b, ",".join(b_codes))

c_codes = [r["回填编号"] for r in C]
exp_c = ["REC-V27-%03d" % i for i in range(9, 17)]
ok("C_numbering_continuous", c_codes == exp_c, ",".join(c_codes))

# 4. 枚举合法
bad_concl = [(r["检查编号"], r["结论"]) for r in B if r["结论"] not in LEGAL_CONCL]
ok("B_conclusion_enum_legal", not bad_concl, str(bad_concl))

bad_status = [(r["任务编号"], r["任务状态"]) for r in A if r["任务状态"] not in LEGAL_TASK_STATUS]
ok("A_task_status_enum_legal", not bad_status, str(bad_status))

bad_backfill = [(r["回填编号"], r["回填状态"]) for r in C if not r["回填状态"].startswith("已回填")]
ok("C_backfill_status_legal", not bad_backfill, str(bad_backfill))

# 5. 外键溯源
ok("A_customer_fk", "CUST-V2-0001" in A[0]["关联客户编号"], A[0]["关联客户编号"])
ok("A_sku_fk", "SKU-V26-001" in A[0]["关联SKU编号"] and "SKU-JW-152888899" in A[0]["关联SKU编号"],
   A[0]["关联SKU编号"])
ok("C_task_fk", all(r["关联任务编号"] == "TASK-V27-001" for r in C),
   ",".join(sorted({r["关联任务编号"] for r in C})))

# 6. 阻断编号合法：自有 BLK-V27-009~014；主体域 BLK-V27-001~008；
#    供货域按总指挥裁决重排 BLK-V27-015~022；历史 BLK-V26-001~020；不适用占位
blk_pat = re.compile(r"BLK-(V27|V26)-(\d{3})")
own_blk = {"BLK-V27-%03d" % i for i in range(9, 15)}
subject_blk = {"BLK-V27-%03d" % i for i in range(1, 9)}
supply_blk = {"BLK-V27-%03d" % i for i in range(15, 23)}
v26_blk = {"BLK-V26-%03d" % i for i in range(1, 21)}
legal_v27 = own_blk | subject_blk | supply_blk
bad_blk = []
cross_domain = []
blk_refs = set()
for r in B:
    field = r["关联阻断编号"]
    codes = blk_pat.findall(field)
    if not codes:
        if not field.strip().startswith("—"):
            bad_blk.append((r["检查编号"], field))
        continue
    row_codes = [m.group(0) for m in blk_pat.finditer(field)]
    for code in row_codes:
        blk_refs.add(code)
        if code.startswith("BLK-V27") and code not in legal_v27:
            bad_blk.append((r["检查编号"], code))
        if code.startswith("BLK-V26") and code not in v26_blk:
            bad_blk.append((r["检查编号"], code))
    # 跨域一致性：闸门一主体行不得出现供货域新号；闸门二供货行不得出现主体域旧号
    gate = r["所属闸门"]
    for code in row_codes:
        if gate.startswith("闸门一") and code in supply_blk:
            cross_domain.append((r["检查编号"], code))
        if gate.startswith("闸门二") and code in subject_blk:
            cross_domain.append((r["检查编号"], code))
ok("blocker_refs_legal", not bad_blk, str(bad_blk))
ok("blocker_domain_consistent", not cross_domain, str(cross_domain))

# 供货域旧号 001~008 不得出现在供货语境（闸门二 / 供货域标注 / 供货溯源字段）
old_supply_pat = re.compile(r"BLK-V27-00[1-8]")
old_in_supply = []
for r in B:
    if r["所属闸门"].startswith("闸门二"):
        for m in old_supply_pat.finditer(r["关联阻断编号"] + r["证据位置"]):
            old_in_supply.append((r["检查编号"], m.group(0)))
ok("no_old_supply_code_in_gate2", not old_in_supply, str(old_in_supply))

# 自有阻断在摘要 JSON 中连续 009~014
sum_fp = os.path.join(IDX, "wp6_build_summary.json")
own_in_sum = []
if os.path.exists(sum_fp):
    summary = json.load(io.open(sum_fp, "r", encoding="utf-8"))
    own_in_sum = summary["own_blockers"]
    ok("own_blockers_continuous", own_in_sum == sorted(own_blk), ",".join(own_in_sum))
else:
    result["warnings"].append("wp6_build_summary.json 不存在")

# 7. 结论分布
dist = Counter(r["结论"] for r in B)
ok("distribution_match", dict(dist) == EXPECT_DIST, str(dict(dist)))

# 8. 虚构扫描：禁止肯定性实值（库存数/交期/供应商认定/授权编号/资质编号/价格/成交/反馈结论）
forbidden = [
    (re.compile(r"\d+(?:\.\d+)?\s*元(?![/／]称)"), "价格/金额实值"),
    (re.compile(r"库存[数量].{0,6}\d+"), "库存数实值"),
    (re.compile(r"交期.{0,4}\d+\s*(天|日)"), "交期天数实值"),
    (re.compile(r"(授权凭证号|凭证号|资质编号|授权编号)[:：]\s*[A-Z0-9]"), "凭证/编号实值"),
    (re.compile(r"(已成交|成交金额\s*\d|客户反馈(明确|正面|满意|拒绝|无回应)|需求明确)"), "成交/反馈结论"),
    (re.compile(r"毛利\s*(为|=\s*\d|\d)"), "毛利实值"),
]
SKU_NAME = "天章 （TANGO）新绿天章A4打印纸 70g 500张*5包 双面打印复印纸"
fabrication = []
def scan_text(label, text):
    text = text.replace(SKU_NAME, "")  # SKU 名称为底座 L1 原值，剔除后再扫
    for pat, tag in forbidden:
        for m in pat.finditer(text):
            fabrication.append((label, tag, m.group(0)))

for fn in CSV_FILES:
    for r in read_csv(fn):
        for col, val in r.items():
            scan_text("%s:%s" % (fn, col), val)
for fn in ["D_内部闭环测试报告.md", "E_下一阶段放行条件.md"]:
    fp = os.path.join(OUT, fn)
    if os.path.exists(fp):
        scan_text(fn, io.open(fp, "r", encoding="utf-8").read())
ok("no_fabricated_facts", not fabrication, str(fabrication))

# 9. 审批人不得为已指定具体真人（岗位角色允许；「待指定」类措辞允许）
bad_approver = []
for r in A:
    if "审批人" in r and not re.search(r"待指定|00杨炒饭|部门负责人|财务|法务|系统主管", r["审批溯源"]):
        bad_approver.append(r["任务编号"])
ok("no_fixed_approver", not bad_approver, str(bad_approver))

# 10. 日期扫描：除基准日 2026-11-28 外，不得出现批复/授权生效日期
date_pat = re.compile(r"\d{4}-\d{2}-\d{2}")
date_bad = []
for fn in CSV_FILES:
    for r in read_csv(fn):
        for col, val in r.items():
            for d in date_pat.findall(val):
                if d != "2026-11-28":
                    date_bad.append((fn, col, d))
ok("no_fabricated_approval_date", not date_bad, str(date_bad))

# 11. D/E 报告覆盖任务与自有阻断
d_text = io.open(os.path.join(OUT, "D_内部闭环测试报告.md"), encoding="utf-8").read() if os.path.exists(os.path.join(OUT, "D_内部闭环测试报告.md")) else ""
e_text = io.open(os.path.join(OUT, "E_下一阶段放行条件.md"), encoding="utf-8").read() if os.path.exists(os.path.join(OUT, "E_下一阶段放行条件.md")) else ""
ok("D_covers_task", "TASK-V27-001" in d_text)
missing_blk = [b for b in sorted(own_blk) if b not in d_text]
ok("D_covers_all_own_blockers", not missing_blk, str(missing_blk))
ok("E_covers_gates", all(k in e_text for k in ["数据权限闸门", "主体闸门", "供货闸门", "审批闸门", "总指挥"]))

# 12. 基线哈希 0 变更
snap_fp = os.path.join(IDX, "baseline_hash_snapshot.json")
bad = []
if os.path.exists(snap_fp):
    snap = json.load(io.open(snap_fp, "r", encoding="utf-8"))
    for rel, expect in snap.get("files", {}).items():
        fp = os.path.join(BASE, rel)
        if not os.path.exists(fp):
            bad.append((rel, "missing")); continue
        h = hashlib.sha256(io.open(fp, "rb").read()).hexdigest()
        if h != expect:
            bad.append((rel, "hash_changed"))
    ok("baseline_hash_unchanged", not bad, "changed=%s" % str(bad[:5]))
    ok("baseline_file_count", len(snap.get("files", {})) == 386, "files=%d" % len(snap.get("files", {})))
else:
    result["warnings"].append("baseline_hash_snapshot.json 不存在，跳过基线哈希校验")

# 13. 回执摘要
result["receipt"] = {
    "paths": {fn: os.path.relpath(os.path.join(OUT, fn), V27) for fn in FILES},
    "row_counts": {"A": len(A), "B": len(B), "C": len(C)},
    "conclusion_distribution": dict(dist),
    "own_blockers": sorted(own_blk),
    "blocker_refs": sorted(blk_refs),
    "internal_loop_closed": "部分：内部八步环节形式跑通留痕；业务准备闭环未形成，未达外部放行",
}
result["summary"] = {
    "A_rows": len(A), "B_rows": len(B), "C_rows": len(C),
    "conclusion_distribution": dict(dist),
    "own_blockers": sorted(own_blk),
    "passed": len(result["checks"]), "failed": len(result["errors"]),
}

out = os.path.join(IDX, "wp6_selfcheck.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print(json.dumps(result["summary"], ensure_ascii=False))
if result["errors"]:
    print("ERRORS:")
    for e in result["errors"]:
        print(" -", e)
    sys.exit(1)
print("selfcheck OK ->", out)
