# -*- coding: utf-8 -*-
"""WP5 自检：编号连续、分类枚举合法、审批要素无虚构批复、基线哈希 0 变更（标准库，禁 pandas）。"""
import csv, os, io, json, hashlib, datetime, re

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.7_单通道业务能力验证与权限落地战"
OUT = os.path.join(ROOT, "05_分渠道授权核验")
SNAP = os.path.join(ROOT, "09_证据索引", "baseline_hash_snapshot.json")
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战"]

CATEGORIES = ["可内部准备", "待审批", "待授权", "禁止执行", "待核验"]
DIM_LEGAL = {
    "渠道合法性": {"待核验", "未取得"},
    "使用对象明确性": {"明确", "不明确"},
    "动作明确性": {"明确", "不明确"},
    "执行人明确性": {"明确", "不明确"},
    "审批人明确性": {"明确", "不明确"},
    "期限明确性": {"明确", "不明确"},
    "授权证据明确性": {"未取得", "待核验"},
    "撤销条件明确性": {"明确", "不明确"},
}

errors, warnings = [], []


def read_csv(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def has_bom(path):
    with open(path, "rb") as f:
        return f.read(3) == b"\xef\xbb\xbf"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


# 1. A 表结构与编号连续 ------------------------------------------------------
a_path = os.path.join(OUT, "A_分渠道授权核验表.csv")
a_rows = read_csv(a_path)
if len(a_rows) != 11:
    errors.append(f"A 表行数={len(a_rows)}，应为 11")

expected_ids = [f"CH-V27-{i:03d}" for i in range(1, 12)]
actual_ids = [r["编号"] for r in a_rows]
if actual_ids != expected_ids:
    errors.append(f"A 表编号不连续/不匹配：{actual_ids}")

for r in a_rows:
    if r["分类"] not in CATEGORIES:
        errors.append(f"{r['编号']} 分类非法：{r['分类']}")
    for col, legal in DIM_LEGAL.items():
        if r[col] not in legal:
            errors.append(f"{r['编号']} {col} 取值非法：{r[col]}")
    # 虚构批复扫描：审批人/执行人/期限/对象在无授权前不得登记为「明确」
    if r["审批人明确性"] == "明确":
        errors.append(f"{r['编号']} 审批人明确性=明确，存在虚构批复风险")
    if r["执行人明确性"] == "明确":
        errors.append(f"{r['编号']} 执行人明确性=明确，存在虚构指派风险")
    if r["期限明确性"] == "明确":
        errors.append(f"{r['编号']} 期限明确性=明确，存在虚构期限风险")
    if r["使用对象明确性"] == "明确":
        errors.append(f"{r['编号']} 使用对象明确性=明确，主体未核验不得认定对象成立")
    if r["授权证据明确性"] == "已取得":
        errors.append(f"{r['编号']} 授权证据=已取得，无证据不得认定")
    # 分类为禁止执行/待授权/待核验/待审批时，备注/缺口不得出现肯定性批复结论；
    # 「审批通过」仅在前提/解除条件/否定语境出现（如「无审批通过记录」），不单独命中。
    for bad in ["已授权", "已批准", "已成交", "可供货", "已核验主体"]:
        if bad in r["备注"] or bad in r["缺口"]:
            errors.append(f"{r['编号']} 出现未授权肯定性表述：{bad}")

dist = {c: 0 for c in CATEGORIES}
for r in a_rows:
    dist[r["分类"]] += 1

# 2. C / D 表行数与枚举 -------------------------------------------------------
c_path = os.path.join(OUT, "C_待审批清单.csv")
d_path = os.path.join(OUT, "D_下一步审批任务.csv")
c_rows = read_csv(c_path)
d_rows = read_csv(d_path)
if len(c_rows) != 11:
    errors.append(f"C 表行数={len(c_rows)}，应为 11")
if len(d_rows) != 11:
    errors.append(f"D 表行数={len(d_rows)}，应为 11")
for r in c_rows:
    if r["分类"] not in CATEGORIES:
        errors.append(f"C 表 {r['编号']} 分类非法：{r['分类']}")
    if r["分类"] == "可内部准备":
        warnings.append(f"C 表 {r['编号']} 为可内部准备项，请复核")
# D 表序号连续 1..11
d_seq = [r["建议序号"] for r in d_rows]
if d_seq != [str(i) for i in range(1, 12)]:
    errors.append(f"D 表序号不连续：{d_seq}")
# D 表不得预占真实审批编号
for r in d_rows:
    if re.match(r"^(APR|PER)-V27-\d", r["拟申请编号草案"]):
        errors.append(f"D 表 {r['建议序号']} 预占了真实审批编号：{r['拟申请编号草案']}")

# 3. CSV BOM 检查 -------------------------------------------------------------
for p in (a_path, c_path, d_path):
    if not has_bom(p):
        errors.append(f"缺少 utf-8-sig BOM：{p}")

# 4. 基线哈希 0 变更 ----------------------------------------------------------
with io.open(SNAP, "r", encoding="utf-8") as f:
    snap = json.load(f)
snap_files = snap["files"]
current = {}
for d in HIST:
    root = os.path.join(BASE, d)
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".csv", ".json", ".md", ".py")):
                fp = os.path.join(dp, fn)
                current[os.path.relpath(fp, BASE)] = sha(fp)

changed, missing, added = [], [], []
for rel, h in snap_files.items():
    if rel not in current:
        missing.append(rel)
    elif current[rel] != h:
        changed.append(rel)
for rel in current:
    if rel not in snap_files:
        added.append(rel)

baseline_ok = not changed and not missing
if changed:
    errors.append(f"基线文件哈希变更 {len(changed)} 个：{changed[:5]}")
if missing:
    errors.append(f"基线快照缺失文件 {len(missing)} 个：{missing[:5]}")
if added:
    warnings.append(f"历史目录新增未入快照文件 {len(added)} 个：{added[:5]}")

# 5. 汇总 ---------------------------------------------------------------------
result = {
    "check_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "baseline_date": "2026-11-28",
    "deliverables": {
        "A": {"path": a_path, "rows": len(a_rows)},
        "B": {"path": os.path.join(OUT, "B_权限边界报告.md"), "rows": None},
        "C": {"path": c_path, "rows": len(c_rows)},
        "D": {"path": d_path, "rows": len(d_rows)},
    },
    "category_distribution": dist,
    "baseline": {
        "snapshot_files": len(snap_files),
        "current_files": len(current),
        "changed": changed,
        "missing": missing,
        "added": added,
        "unchanged": baseline_ok,
    },
    "errors": errors,
    "warnings": warnings,
    "passed": not errors,
}

out_json = os.path.join(ROOT, "09_证据索引", "wp5_selfcheck.json")
with io.open(out_json, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print(json.dumps({
    "passed": result["passed"],
    "rows": {"A": len(a_rows), "C": len(c_rows), "D": len(d_rows)},
    "distribution": dist,
    "baseline_ok": baseline_ok,
    "errors": errors,
    "warnings": warnings,
}, ensure_ascii=False, indent=1))
print("json:", out_json)
