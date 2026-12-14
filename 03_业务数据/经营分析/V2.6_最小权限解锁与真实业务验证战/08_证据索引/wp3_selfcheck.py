# -*- coding: utf-8 -*-
"""WP3 交付物自检（仅标准库）。
校验：文件齐备、CSV BOM、编号连续、状态分布、空态字段无虚构肯定值、
指标与 recon 快照一致、占位编号未选样、基线哈希不变。
输出：08_证据索引\\wp3_selfcheck.json
"""
import csv, io, json, os, re, hashlib, datetime, sys

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V26 = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战")
OUT = os.path.join(V26, "03_供货能力解锁")
IDX = os.path.join(V26, "08_证据索引")

FILES = ["A_供货验证清单.csv", "B_供货证据索引.csv", "C_SKU核验结果.md",
         "D_供货阻断报告.md", "E_供货能力更新机制.md", "F_供货能力操作手册.md"]

result = {"check_at": datetime.datetime.now().isoformat(timespec="seconds"),
          "campaign": "V2.6", "wp": "WP3", "checks": [], "errors": [], "warnings": []}

def ok(name, passed, detail=""):
    result["checks"].append({"item": name, "passed": bool(passed), "detail": detail})
    if not passed:
        result["errors"].append("%s: %s" % (name, detail))

# 1. 文件齐备与 BOM
for fn in FILES:
    fp = os.path.join(OUT, fn)
    exists = os.path.exists(fp)
    ok("file_exists:" + fn, exists)
    if exists and fn.endswith(".csv"):
        with io.open(fp, "rb") as f:
            head = f.read(3)
        ok("bom:" + fn, head == b"\xef\xbb\xbf", "BOM=%r" % (head,))

def read_csv(fn):
    fp = os.path.join(OUT, fn)
    with io.open(fp, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

A = read_csv("A_供货验证清单.csv")
B = read_csv("B_供货证据索引.csv")

# 2. 编号连续
a_codes = [r["V26样本编号"] for r in A]
expected = ["SKU-V26-%03d" % i for i in range(1, len(A) + 1)]
ok("A_numbering_continuous", a_codes == expected, ",".join(a_codes))
ok("A_row_limit", len(A) <= 5, "rows=%d" % len(A))

b_codes = [r["证据编号"] for r in B]
exp_b = ["EV-SUP-V26-%03d" % i for i in range(1, len(B) + 1)]
ok("B_numbering_continuous", b_codes == exp_b, "rows=%d; range=%s~%s" % (len(B), b_codes[0], b_codes[-1]))

# 2b. 跨表重号扫描：收集 V2.6 全部 CSV 的 EV- 编号，供货证据 EV-SUP-V26- 不得与其他 WP 的 EV-V26- 重号
import glob
other_ev, sup_ev = {}, set(b_codes)
for csv_path in glob.glob(os.path.join(V26, "**", "*.csv"), recursive=True):
    with io.open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for v in row.values():
                if isinstance(v, str) and v.startswith("EV-"):
                    if v.startswith("EV-SUP-V26-"):
                        continue
                    other_ev.setdefault(v, set()).add(os.path.relpath(csv_path, V26))
collision = sorted(sup_ev & set(other_ev))
ok("no_cross_table_collision", not collision, "供货证据 %d 条；其他 WP EV 编号 %d 个；重号=%s"
   % (len(sup_ev), len(other_ev), collision))

# 3. 状态分布
statuses = [r["状态"] for r in A]
dist = {}
for s in statuses:
    dist[s] = dist.get(s, 0) + 1
result["status_distribution"] = dist
ok("all_pending", set(statuses) == {"待核验"}, "分布=%s" % dist)
ok("none_suppliable", "可供货" not in statuses, "未出现可供货")

# 4. 占位编号未选样
ok("placeholder_excluded", all(r["原SKU编号"] != "SKU-JW-None" for r in A),
   "样本=%s" % ",".join(r["原SKU编号"] for r in A))

# 5. 空态字段无虚构肯定值
fabrication_hits = []
for r in A:
    if not r["供应商"].startswith("待核验"):
        fabrication_hits.append((r["V26样本编号"], "供应商", r["供应商"]))
    if not r["供货渠道"].startswith("待核验"):
        fabrication_hits.append((r["V26样本编号"], "供货渠道", r["供货渠道"]))
    if r["库存时间"].strip():
        fabrication_hits.append((r["V26样本编号"], "库存时间", r["库存时间"]))
    if not r["交付周期"].startswith("待核验"):
        fabrication_hits.append((r["V26样本编号"], "交付周期", r["交付周期"]))
    if not r["成本来源及授权状态"].startswith("成本未授权"):
        fabrication_hits.append((r["V26样本编号"], "成本", r["成本来源及授权状态"]))
    # 价格有效期不得出现具体日期
    if re.search(r"\d{4}-\d{2}-\d{2}", r["价格来源及有效期"]):
        fabrication_hits.append((r["V26样本编号"], "价格有效期", r["价格来源及有效期"]))
    # 库存数量不得填数字
    if re.search(r"\d+", r["库存证据"]):
        fabrication_hits.append((r["V26样本编号"], "库存证据含数字", r["库存证据"]))
ok("no_fabrication", not fabrication_hits, str(fabrication_hits))

# 6. 指标与 recon 快照一致
with io.open(os.path.join(IDX, "wp3_recon.json"), "r", encoding="utf-8") as f:
    recon = {s["sku_id"]: s for s in json.load(f)["samples"]}
mismatch = []
for r in A:
    s = recon.get(r["原SKU编号"])
    if not s:
        mismatch.append((r["原SKU编号"], "not in recon")); continue
    for a_key, r_key in [("背景成交行次", "line_count"), ("背景销量", "qty"),
                         ("背景成交客户数", "cust_count"), ("背景涉及订单数", "order_count")]:
        if str(r[a_key]) != str(s[r_key]):
            mismatch.append((r["原SKU编号"], a_key, r[a_key], s[r_key]))
    if abs(float(r["背景成交金额(元)"]) - s["line_amt"]) > 0.01:
        mismatch.append((r["原SKU编号"], "金额", r["背景成交金额(元)"], s["line_amt"]))
ok("metrics_match_recon", not mismatch, str(mismatch))

# 7. B 表证据类别齐全（每 SKU 7 类）
classes_by_sku = {}
for r in B:
    classes_by_sku.setdefault(r["原SKU编号"], set()).add(r["证据类别"])
need = {"供应商", "供货渠道", "库存", "授权书", "资质", "履约", "成本价格"}
b_bad = {k: sorted(v ^ need) for k, v in classes_by_sku.items() if v != need}
ok("B_evidence_classes", not b_bad, str(b_bad))

# 8. 基线哈希不变
snap_fp = os.path.join(IDX, "baseline_hash_snapshot.json")
if os.path.exists(snap_fp):
    with io.open(snap_fp, "r", encoding="utf-8") as f:
        snap = json.load(f)
    bad = []
    for rel, expect in snap.get("files", {}).items():
        fp = os.path.join(BASE, rel)
        if not os.path.exists(fp):
            bad.append((rel, "missing")); continue
        h = hashlib.sha256(io.open(fp, "rb").read()).hexdigest()
        if h != expect:
            bad.append((rel, "hash_changed"))
    ok("baseline_hash_unchanged", not bad, str(bad))
else:
    result["warnings"].append("baseline_hash_snapshot.json 不存在，跳过基线哈希校验")

# 9. MD 红线关键词：「可供货」仅允许出现在档位枚举、转档规则或否定语境
NEG_PAT = ["不代表当前可供货", "不得转「可供货」", "反向推定可供货", "无证据不等于不可供货",
           "不得直接判「不可供货」", "/ 可供货", "可供货 /", "→ 可供货"]
for fn in ["C_SKU核验结果.md", "D_供货阻断报告.md", "E_供货能力更新机制.md", "F_供货能力操作手册.md"]:
    fp = os.path.join(OUT, fn)
    if not os.path.exists(fp):
        continue
    for line in io.open(fp, "r", encoding="utf-8"):
        if "可供货" in line and not any(p in line for p in NEG_PAT):
            result["warnings"].append("%s 出现非规则语境「可供货」：%s" % (fn, line.strip()))

# 10. 不可供货/无法核验清单
result["unavailable_skus"] = [r["原SKU编号"] for r in A if r["状态"] in ("暂不可供", "已阻断")]
result["unverifiable_skus"] = [r["原SKU编号"] for r in A if r["状态"] in ("待核验", "无法核验")]

result["summary"] = {
    "A_rows": len(A), "B_rows": len(B),
    "status_distribution": dist,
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
