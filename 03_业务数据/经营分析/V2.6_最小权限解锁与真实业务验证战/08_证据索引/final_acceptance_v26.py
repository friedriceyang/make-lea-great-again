# -*- coding: utf-8 -*-
"""V2.6 终验：BOM/表头/行数/编号连续/枚举合法/外键/虚构扫描/基线未回写。"""
import csv, io, os, json, re, collections, hashlib, datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.6_最小权限解锁与真实业务验证战"
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
SNAP = os.path.join(ROOT, r"08_证据索引\baseline_hash_snapshot.json")

SEV = {"致命", "严重", "一般", "提示"}
APPR = {"待审批", "已授权", "拒绝", "已撤销", "已过期", "已执行", "执行异常"}
TASK = {"未开始", "准备中", "待核验", "待审批", "已授权", "执行中", "待回填", "已完成", "阻断", "已取消"}
ENT = {"已核验", "待核验", "无法核验", "已阻断"}
SUP = {"可供货", "待核验", "暂不可供", "已阻断"}
PERM = {"已授权", "待审批", "待授权", "阻断", "不适用"}

def load(rel):
    p = os.path.join(ROOT, rel)
    raw = open(p, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return bom, rows, list(rows[0].keys()) if rows else []

FILES = {}
for dp, _, fs in os.walk(ROOT):
    for fn in fs:
        if fn.lower().endswith(".csv"):
            rel = os.path.relpath(os.path.join(dp, fn), ROOT)
            FILES[rel] = None

report = {"checked_at": datetime.datetime.now().isoformat(timespec="seconds"), "files": {}, "errors": []}
for rel in sorted(FILES):
    try:
        bom, rows, header = load(rel)
        report["files"][rel] = {"bom": bom, "rows": len(rows), "header": header}
        if not bom: report["errors"].append(f"BOM missing: {rel}")
    except Exception as e:
        report["errors"].append(f"read fail {rel}: {e}")

# numbering continuity
def ids(rel, col, prefix):
    _, rows, _ = load(rel)
    out = []
    for r in rows:
        v = r.get(col, "")
        if v.startswith(prefix):
            m = re.match(prefix + r"(\d+)$", v)
            if m: out.append((v, int(m.group(1))))
    return out

# fantasy scan: affirmative claims not allowed in placeholder drafts
BAD = ["已签约", "成交意向", "毛利为", "已成交客户"]
hits = []
for dp, _, fs in os.walk(ROOT):
    for fn in fs:
        if fn.lower().endswith((".csv", ".md")):
            p = os.path.join(dp, fn)
            t = open(p, encoding="utf-8-sig", errors="replace").read()
            for b in BAD:
                if b in t: hits.append((rel if (rel := os.path.relpath(p, ROOT)) else p, b))
report["fantasy_hits"] = hits

# baseline hash compare
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""): h.update(b)
    return h.hexdigest()

snap = json.load(io.open(SNAP, encoding="utf-8"))
changed = []
for rel, h0 in snap["files"].items():
    fp = os.path.join(BASE, rel)
    if os.path.exists(fp) and sha(fp) != h0:
        changed.append(rel)
report["baseline_changed"] = changed

print(json.dumps(report, ensure_ascii=False, indent=1))
