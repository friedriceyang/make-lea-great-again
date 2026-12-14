# -*- coding: utf-8 -*-
"""WP7 复盘复算底稿：实读 V2.7 WP1~WP6 交付物，统计行数/编号段/状态分布，输出 wp7_recon.json。
仅标准库；只读历史基线；不回写任何历史文件。"""
import csv, io, os, json, re, hashlib, collections

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.7_单通道业务能力验证与权限落地战"
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
SNAP = os.path.join(ROOT, "09_证据索引", "baseline_hash_snapshot.json")

HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战"]

def read_csv(rel):
    p = os.path.join(ROOT, rel)
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows

def col(rows, name):
    return [r.get(name, "") for r in rows]

def dist(rows, name):
    return dict(collections.Counter(r.get(name, "") for r in rows))

def seg_nums(prefix, vals):
    out = []
    for v in vals:
        m = re.match(prefix + r"-(\d{3})", v or "")
        if m:
            out.append(int(m.group(1)))
    return out

report = {}

# WP1
wp1 = {
    "B_真实可用功能清单.csv": "01_G采通权限验证",
    "C_权限边界清单.csv": "01_G采通权限验证",
    "D_数据来源与证据索引.csv": "01_G采通权限验证",
    "E_能力限制与阻断清单.csv": "01_G采通权限验证",
}
wp1_stat = {}
for fn, d in wp1.items():
    rows = read_csv(os.path.join(d, fn))
    wp1_stat[fn] = {"rows": len(rows)}
    if fn.startswith("B_"):
        wp1_stat[fn]["类别分布"] = dist(rows, "类别")
    if fn.startswith("E_"):
        wp1_stat[fn]["类别分布"] = dist(rows, "类别")
        wp1_stat[fn]["编号"] = col(rows, "编号")
report["WP1"] = wp1_stat

# WP2
wp2_a = read_csv(r"02_客户主体核验\A_0001主体核验任务.csv")
wp2_b = read_csv(r"02_客户主体核验\B_四证核验清单.csv")
wp2_c = read_csv(r"02_客户主体核验\C_主体证据索引.csv")
report["WP2"] = {
    "A_rows": len(wp2_a), "B_rows": len(wp2_b), "C_rows": len(wp2_c),
    "A_状态分布": dist(wp2_a, "任务状态"),
    "A_核验状态分布": dist(wp2_a, "核验状态"),
    "B_核验状态分布": dist(wp2_b, "核验状态"),
    "A_编号": col(wp2_a, "核验编号"),
    "B_编号": col(wp2_b, "核验编号"),
    "C_编号": col(wp2_c, "证据编号"),
}

# WP3
wp3_a = read_csv(r"03_数据授权申请\A_最小权限申请任务清单.csv")
wp3_b = read_csv(r"03_数据授权申请\B_申请状态回执.csv")
wp3_d = read_csv(r"03_数据授权申请\D_下一步授权申请任务.csv")
report["WP3"] = {
    "A_rows": len(wp3_a), "B_rows": len(wp3_b), "D_rows": len(wp3_d),
    "A_申请状态分布": dist(wp3_a, "申请状态"),
    "B_申请状态分布": dist(wp3_b, "申请状态"),
    "B_继承现状分布": dist(wp3_b, "继承权限现状"),
    "A_编号": col(wp3_a, "申请编号"),
    "B_回执编号": col(wp3_b, "回执编号"),
    "B_申请编号": col(wp3_b, "申请编号"),
}

# WP4
wp4_a = read_csv(r"04_供货证据验证\A_证据路径清单.csv")
wp4_b = read_csv(r"04_供货证据验证\B_供货证据获取记录.csv")
wp4_e = read_csv(r"04_供货证据验证\E_下一步核验任务.csv")
report["WP4"] = {
    "A_rows": len(wp4_a), "B_rows": len(wp4_b), "E_rows": len(wp4_e),
    "A_现状分布": dist(wp4_a, "现状"),
    "B_证据有效性分布": dist(wp4_b, "证据有效性"),
    "E_任务状态分布": dist(wp4_e, "任务状态"),
    "A_编号": col(wp4_a, "证据编号"),
    "B_编号": col(wp4_b, "记录编号"),
    "B_FK": col(wp4_b, "证据编号"),
    "E_编号": col(wp4_e, "任务编号"),
}

# WP5
wp5_a = read_csv(r"05_分渠道授权核验\A_分渠道授权核验表.csv")
wp5_c = read_csv(r"05_分渠道授权核验\C_待审批清单.csv")
wp5_d = read_csv(r"05_分渠道授权核验\D_下一步审批任务.csv")
report["WP5"] = {
    "A_rows": len(wp5_a), "C_rows": len(wp5_c), "D_rows": len(wp5_d),
    "A_分类分布": dist(wp5_a, "分类"),
    "A_编号": col(wp5_a, "编号"),
    "C_编号": col(wp5_c, "编号"),
}

# WP6
wp6_a = read_csv(r"06_内部业务准备闭环\A_内部业务准备任务.csv")
wp6_b = read_csv(r"06_内部业务准备闭环\B_三闸门复核记录.csv")
wp6_c = read_csv(r"06_内部业务准备闭环\C_任务回填记录.csv")
report["WP6"] = {
    "A_rows": len(wp6_a), "B_rows": len(wp6_b), "C_rows": len(wp6_c),
    "A_任务状态": col(wp6_a, "任务状态"),
    "B_结论分布": dist(wp6_b, "结论"),
    "B_闸门分布": dist(wp6_b, "所属闸门"),
    "C_回填状态分布": dist(wp6_c, "回填状态"),
    "B_编号": col(wp6_b, "检查编号"),
    "C_编号": col(wp6_c, "回填编号"),
}

# 基线哈希比对
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

with io.open(SNAP, "r", encoding="utf-8") as f:
    snap = json.load(f)
files = snap["files"]
changed, missing, missing_now = [], [], []
for rel, h0 in files.items():
    fp = os.path.join(BASE, rel)
    if not os.path.exists(fp):
        missing.append(rel)
        continue
    if sha(fp) != h0:
        changed.append(rel)
for d in HIST:
    root = os.path.join(BASE, d)
    if not os.path.isdir(root):
        continue
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".csv", ".json", ".md", ".py")):
                fp = os.path.join(dp, fn)
                rel = os.path.relpath(fp, BASE)
                if rel not in files:
                    missing_now.append(rel)
report["baseline"] = {
    "snapshot_files": len(files),
    "changed": changed,
    "missing_in_disk": missing,
    "added_in_history": missing_now,
}

out = os.path.join(ROOT, "09_证据索引", "wp7_recon.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)
print(json.dumps(report["baseline"], ensure_ascii=False))
print("WP2", report["WP2"]["A_rows"], report["WP2"]["B_rows"], report["WP2"]["C_rows"])
print("WP3", report["WP3"]["A_rows"], report["WP3"]["B_rows"], report["WP3"]["D_rows"], report["WP3"]["B_继承现状分布"])
print("WP4", report["WP4"]["A_rows"], report["WP4"]["B_rows"], report["WP4"]["E_rows"], report["WP4"]["A_现状分布"])
print("WP5", report["WP5"]["A_rows"], report["WP5"]["A_分类分布"])
print("WP6", report["WP6"]["A_rows"], report["WP6"]["B_rows"], report["WP6"]["C_rows"], report["WP6"]["B_结论分布"])
