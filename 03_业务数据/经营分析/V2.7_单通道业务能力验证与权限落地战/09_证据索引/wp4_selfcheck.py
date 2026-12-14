# -*- coding: utf-8 -*-
"""
WP4 SKU-V26-001 供货证据路径验证 · 自检脚本
- 校验：五份交付物存在、CSV BOM、编号连续、外键溯源、虚构扫描、背景指标与 recon 一致、
  基线哈希 0 变更；输出 wp4_selfcheck.json。
- 仅标准库；只读历史基线；不回写。
"""
import csv
import hashlib
import io
import json
import os
import re
import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
ROOT = os.path.join(BASE, r"V2.7_单通道业务能力验证与权限落地战")
OUT = os.path.join(ROOT, r"04_供货证据验证")
IDX = os.path.join(ROOT, r"09_证据索引")
SNAP = os.path.join(IDX, "baseline_hash_snapshot.json")
RECON = os.path.join(IDX, "wp4_recon.json")

SAMPLE = "SKU-V26-001"
SKU = "SKU-JW-152888899"
HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战"]

FILES = ["A_证据路径清单.csv", "B_供货证据获取记录.csv", "C_供货核验阻断报告.md",
         "D_供货证据更新机制.md", "E_下一步核验任务.csv"]

checks = []
errors = []
warnings = []

def add(item, passed, detail=""):
    checks.append({"item": item, "passed": bool(passed), "detail": detail})
    if not passed:
        errors.append(item)

def read_csv(name):
    p = os.path.join(OUT, name)
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

# 1. 文件存在 + BOM
for fn in FILES:
    p = os.path.join(OUT, fn)
    add(f"file_exists:{fn}", os.path.exists(p))
    if fn.endswith(".csv"):
        with open(p, "rb") as f:
            bom = f.read(3)
        add(f"bom:{fn}", bom == b"\xef\xbb\xbf", f"BOM={bom!r}")

A = read_csv("A_证据路径清单.csv")
B = read_csv("B_供货证据获取记录.csv")
E = read_csv("E_下一步核验任务.csv")

# 2. A 编号连续
a_ids = [r["证据编号"] for r in A]
expect_a = [f"SUP-V27-{i:03d}" for i in range(1, len(A) + 1)]
add("A_numbering_continuous", a_ids == expect_a, f"rows={len(A)}; range={a_ids[0]}~{a_ids[-1]}")

# 3. B 编号连续 + FK 溯源
b_ids = [r["记录编号"] for r in B]
expect_b = [f"B-{i:03d}" for i in range(1, len(B) + 1)]
add("B_numbering_continuous", b_ids == expect_b, f"rows={len(B)}")
a_set = set(a_ids)
fk_bad = [r["记录编号"] for r in B if r["证据编号"] not in a_set]
add("B_fk_evidence", not fk_bad, f"悬空={fk_bad}")

# 4. E 编号连续
e_ids = [r["任务编号"] for r in E]
expect_e = [f"SUP-T27-{i:03d}" for i in range(1, len(E) + 1)]
add("E_numbering_continuous", e_ids == expect_e, f"rows={len(E)}")
e_fk_bad = [r["任务编号"] for r in E if r["关联证据编号"].split("；")[0] not in a_set]
add("E_fk_evidence", not e_fk_bad, f"悬空={e_fk_bad}")

# 5. 外键：样本/原 SKU 范围
scope_bad = []
for r in A + B:
    if r["样本编号"] != SAMPLE or r["原SKU编号"] != SKU:
        scope_bad.append((r["证据编号"], r["样本编号"], r["原SKU编号"]))
add("foreign_key_scope", not scope_bad, f"越界={scope_bad}")

# 6. 范围外 SKU 编码扫描（禁止混入 V2.6 其他样本）
all_text = ""
for fn in FILES:
    with io.open(os.path.join(OUT, fn), "r", encoding="utf-8-sig") as f:
        all_text += f.read()
foreign_skus = re.findall(r"SKU-(?:JD|JW)-\d+", all_text)
foreign = [s for s in set(foreign_skus) if s != SKU]
add("no_out_of_scope_sku", not foreign, f"范围外={sorted(foreign)}")

# 6.1 编号整改残留扫描：旧任务前缀 TASK-V27-、旧供货域 BLK 001~008 不得出现
residual_task = re.findall(r"TASK-V27-\d+", all_text)
add("no_residual_task_prefix", not residual_task, f"残留={sorted(set(residual_task))}")
residual_blk = re.findall(r"BLK-V27-00[1-8]", all_text)
add("no_residual_old_block", not residual_blk, f"残留={sorted(set(residual_blk))}")

# 6.2 新供货域阻断号段 015~022 齐备
EXPECTED_BLK = [f"BLK-V27-{i:03d}" for i in range(15, 23)]
blk_ids = sorted(set(re.findall(r"BLK-V27-\d+", all_text)))
add("blk_range_015_022", blk_ids == EXPECTED_BLK, f"实际={blk_ids}")

# 6.3 wp4_* 脚本/JSON 残留扫描（recon 与脚本；selfcheck.json 为本轮新写）
script_residual = []
for fn in os.listdir(IDX):
    if fn.startswith("wp4_") and fn.endswith((".py", ".json")) and fn not in ("wp4_selfcheck.json", "wp4_selfcheck.py"):
        with io.open(os.path.join(IDX, fn), encoding="utf-8") as f:
            t = f.read()
        for bad in re.findall(r"TASK-V27-\d+|BLK-V27-00[1-8]", t):
            script_residual.append(f"{fn}:{bad}")
add("no_residual_in_scripts", not script_residual, f"残留={script_residual}")

# 6.4 明文手机号扫描（11 位大陆手机号；掩码 189****1782 不命中）
MOBILE_RE = re.compile(r"1[3-9]\d{9}")
mobile_hits = MOBILE_RE.findall(all_text)
add("no_plaintext_mobile", not mobile_hits, f"命中={sorted(set(mobile_hits))}")
script_mobile = []
for fn in os.listdir(IDX):
    if fn.startswith("wp4_") and fn.endswith((".py", ".json")) and fn not in ("wp4_selfcheck.json", "wp4_selfcheck.py"):
        with io.open(os.path.join(IDX, fn), encoding="utf-8") as f:
            t = f.read()
        for m in MOBILE_RE.findall(t):
            script_mobile.append(f"{fn}:{m}")
add("no_plaintext_mobile_in_scripts", not script_mobile, f"命中={script_mobile}")

# 7. 虚构扫描：肯定性实值
fab = []
# 7.1 库存数量肯定式
for m in re.finditer(r"库存\s*[0-9]+\s*(件|包|箱|PCS|张|套)", all_text):
    fab.append("库存数量:" + m.group(0))
# 7.2 交期天数肯定式
for m in re.finditer(r"(交期|到货|送达)\s*[0-9]+\s*(日历日|个工作日|天)", all_text):
    fab.append("交期:" + m.group(0))
# 7.3 授权/资质/报告编号肯定式
for m in re.finditer(r"(授权书|资质|报告|认证)编号[:：]\s*[A-Z0-9]{4,}", all_text):
    fab.append("档案编号:" + m.group(0))
# 7.4 当前供货价/成本/限价肯定式（数字挂价格标签）
for m in re.finditer(r"(供货价|采购成本|成本价|限价|挂网价)[:：]\s*[0-9]", all_text):
    fab.append("价格成本:" + m.group(0))
# 7.5 供应商主体肯定式登记（“供应商：/供应商名称=”后接实名）
for m in re.finditer(r"供应商(?:编号|名称)?[:：]\s*[一-龥A-Za-z]", all_text):
    fab.append("供应商实值:" + m.group(0))
add("no_fabrication", not fab, f"命中={fab}")

# 7.6 “可供货”结论仅允许否定语境
for line in all_text.splitlines():
    if "可供货" in line:
        if not re.search(r"不|非|未|禁", line):
            fab.append("可供货肯定结论:" + line.strip())
add("no_suppliable_conclusion", not [x for x in fab if x.startswith("可供货")],
    f"否定语境外命中={[x for x in fab if x.startswith('可供货')]}")

# 8. 背景指标与 recon 一致
with io.open(RECON, encoding="utf-8") as f:
    recon = json.load(f)
v21 = recon["V2.1"]
metric_bad = []
if v21["valid_rows"] != 23: metric_bad.append(f"rows={v21['valid_rows']}")
if v21["amount"] != 66510.15: metric_bad.append(f"amt={v21['amount']}")
if v21["qty"] != 790: metric_bad.append(f"qty={v21['qty']}")
if v21["customers"] != 21: metric_bad.append(f"cust={v21['customers']}")
if v21["orders"] != 23: metric_bad.append(f"ord={v21['orders']}")
add("metrics_match_recon", not metric_bad, f"不符={metric_bad}")

# 9. 基线哈希 0 变更
with io.open(SNAP, encoding="utf-8") as f:
    snap = json.load(f)
changed = []
for rel, old in snap["files"].items():
    fp = os.path.join(BASE, rel)
    if not os.path.exists(fp):
        changed.append(f"缺失:{rel}")
    elif sha(fp) != old:
        changed.append(f"变更:{rel}")
add("baseline_hash_unchanged", not changed, f"变更={changed[:5]}; 共{len(changed)}")

# 10. 现状计数
def bucket(status):
    if status.startswith("阻断"):
        return "阻断"
    if status.startswith("待授权"):
        return "待授权"
    return "可用"

counts = {"可用": 0, "待授权": 0, "阻断": 0}
for r in A:
    counts[bucket(r["现状"])] += 1

# 11. B 取得/未取得计数
obtained = [r for r in B if r["证据有效性"] != "未取得"]
not_obtained = [r for r in B if r["证据有效性"] == "未取得"]

blocker_list = [r["证据编号"] for r in A if bucket(r["现状"]) == "阻断"]

receipt = {
    "paths": {
        "A": "04_供货证据验证\\A_证据路径清单.csv",
        "B": "04_供货证据验证\\B_供货证据获取记录.csv",
        "C": "04_供货证据验证\\C_供货核验阻断报告.md",
        "D": "04_供货证据验证\\D_供货证据更新机制.md",
        "E": "04_供货证据验证\\E_下一步核验任务.csv",
    },
    "row_counts": {"A": len(A), "B": len(B), "E": len(E)},
    "path_distribution": counts,
    "B_obtained": len(obtained),
    "B_not_obtained": len(not_obtained),
    "blocker_list": blocker_list,
    "blk_list": blk_ids,
}

summary = {
    "A_rows": len(A), "B_rows": len(B), "E_rows": len(E),
    "path_counts": counts,
    "B_obtained": len(obtained), "B_not_obtained": len(not_obtained),
    "blocker_list": blocker_list,
    "blk_list": blk_ids,
    "passed": sum(1 for c in checks if c["passed"]),
    "failed": sum(1 for c in checks if not c["passed"]),
}

out = {
    "check_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "campaign": "V2.7", "wp": "WP4",
    "sample": SAMPLE, "sku": SKU,
    "checks": checks, "errors": errors, "warnings": warnings,
    "receipt": receipt,
    "summary": summary,
}
with io.open(os.path.join(IDX, "wp4_selfcheck.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
if errors:
    print("ERRORS:", errors)
