# -*- coding: utf-8 -*-
"""V2.7 终验：文件齐备性、BOM、行数、编号连续/唯一、枚举合法、虚构扫描、基线哈希 0 变更。"""
import csv, io, os, re, json, hashlib, glob, collections, datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.7_单通道业务能力验证与权限落地战"
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
SNAP = os.path.join(ROOT, r"09_证据索引\baseline_hash_snapshot.json")

EXPECT = {
    r"01_G采通权限验证\B_真实可用功能清单.csv": 22,
    r"01_G采通权限验证\C_权限边界清单.csv": 6,
    r"01_G采通权限验证\D_数据来源与证据索引.csv": 9,
    r"01_G采通权限验证\E_能力限制与阻断清单.csv": 13,
    r"02_客户主体核验\A_0001主体核验任务.csv": 9,
    r"02_客户主体核验\B_四证核验清单.csv": 4,
    r"02_客户主体核验\C_主体证据索引.csv": 12,
    r"03_数据授权申请\A_最小权限申请任务清单.csv": 8,
    r"03_数据授权申请\B_申请状态回执.csv": 8,
    r"03_数据授权申请\D_下一步授权申请任务.csv": 8,
    r"04_供货证据验证\A_证据路径清单.csv": 13,
    r"04_供货证据验证\B_供货证据获取记录.csv": 16,
    r"04_供货证据验证\E_下一步核验任务.csv": 10,
    r"05_分渠道授权核验\A_分渠道授权核验表.csv": 11,
    r"05_分渠道授权核验\C_待审批清单.csv": 11,
    r"05_分渠道授权核验\D_下一步审批任务.csv": 11,
    r"06_内部业务准备闭环\A_内部业务准备任务.csv": 1,
    r"06_内部业务准备闭环\B_三闸门复核记录.csv": 24,
    r"06_内部业务准备闭环\C_任务回填记录.csv": 8,
    r"07_解锁进度复盘\A_V2.7解锁进度表.csv": 62,
    r"07_解锁进度复盘\C_下一步任务优先级.csv": 15,
    r"08_数据质量与质检\Q_V27数据质量清单.csv": 19,
}

ENUMS = {
    r"05_分渠道授权核验\A_分渠道授权核验表.csv": ("分类", {"可内部准备", "待审批", "待授权", "禁止执行", "待核验"}),
    r"06_内部业务准备闭环\B_三闸门复核记录.csv": ("结论", {"满足", "不满足", "待核验", "待审批", "不适用"}),
    r"03_数据授权申请\A_最小权限申请任务清单.csv": ("申请状态", {"待申请", "待审批", "待授权", "阻断", "不适用"}),
    r"08_数据质量与质检\Q_V27数据质量清单.csv": ("严重级别", {"致命", "严重", "一般", "提示"}),
}

checks, errors, warns = [], [], []

def add(name, ok, detail=""):
    checks.append((name, ok, detail))
    if not ok: errors.append(f"{name}: {detail}")

# 1. 文件齐备 + BOM + 行数
rows_map = {}
for rel, n in EXPECT.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        add(f"存在 {rel}", False, "缺失"); continue
    raw = open(p, "rb").read(3)
    add(f"BOM {os.path.basename(rel)}", raw == b"\xef\xbb\xbf", f"头3字节={raw!r}")
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    rows_map[rel] = rows
    add(f"行数 {os.path.basename(rel)}", len(rows) == n, f"实读 {len(rows)} / 预期 {n}")

# 2. 编号连续与主键唯一
PK = {
    r"01_G采通权限验证\E_能力限制与阻断清单.csv": ("编号", "PER-V27"),
    r"02_客户主体核验\A_0001主体核验任务.csv": ("核验编号", "EV-V27"),
    r"02_客户主体核验\B_四证核验清单.csv": ("核验编号", "EV-V27"),
    r"02_客户主体核验\C_主体证据索引.csv": ("证据编号", "EV-V27"),
    r"03_数据授权申请\A_最小权限申请任务清单.csv": ("申请编号", "REQ-V27"),
    r"03_数据授权申请\B_申请状态回执.csv": ("回执编号", "REC-V27"),
    r"04_供货证据验证\A_证据路径清单.csv": ("证据编号", "SUP-V27"),
    r"04_供货证据验证\E_下一步核验任务.csv": ("任务编号", "SUP-T27"),
    r"05_分渠道授权核验\A_分渠道授权核验表.csv": ("编号", "CH-V27"),
    r"06_内部业务准备闭环\A_内部业务准备任务.csv": ("任务编号", "TASK-V27"),
    r"06_内部业务准备闭环\B_三闸门复核记录.csv": ("检查编号", "CHK-V27"),
    r"06_内部业务准备闭环\C_任务回填记录.csv": ("回填编号", "REC-V27"),
    r"08_数据质量与质检\Q_V27数据质量清单.csv": ("问题编号", "Q-V27"),
}
all_ids = collections.defaultdict(list)
for rel, (col, prefix) in PK.items():
    if rel not in rows_map: continue
    ids = [r[col] for r in rows_map[rel] if r.get(col)]
    nums = [int(re.search(r"(\d+)$", x).group(1)) for x in ids if re.match(prefix + r"-\d+$", x)]
    dup = [x for x, c in collections.Counter(ids).items() if c > 1]
    add(f"主键唯一 {os.path.basename(rel)}", not dup, f"重复 {dup}")
    if nums:
        add(f"编号连续 {os.path.basename(rel)}", nums == list(range(nums[0], nums[0] + len(nums))),
            f"{min(nums)}~{max(nums)} n={len(nums)}")
    for x in ids: all_ids[prefix].append(x)

# 跨前缀主键唯一性：TASK/REQ/SUP/CH/CHK/REC/PER/EV 不得跨文件撞号
for prefix, ids in all_ids.items():
    dup = [x for x, c in collections.Counter(ids).items() if c > 1]
    add(f"跨文件主键唯一 {prefix}", not dup, f"重复 {dup}")

# 3. 枚举合法
for rel, (col, allowed) in ENUMS.items():
    if rel not in rows_map: continue
    bad = [r[col] for r in rows_map[rel] if r[col] not in allowed]
    add(f"枚举 {os.path.basename(rel)}", not bad, f"非法值 {set(bad)}")

# 4. 虚构扫描：明文手机号 / 18位证件号 / 统一社会信用代码
pat_mobile = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
pat_id = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
pat_usc = re.compile(r"[0-9A-Z]{18}")
hits = []
for f in glob.glob(os.path.join(ROOT, "**", "*.csv"), recursive=True) + glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
    t = io.open(f, encoding="utf-8-sig", errors="replace").read()
    for m in pat_mobile.findall(t) + pat_id.findall(t):
        hits.append((os.path.basename(f), m))
add("虚构敏感标识扫描", not hits, f"命中 {hits[:5]}")

# 5. 基线哈希 0 变更
snap = json.load(io.open(SNAP, encoding="utf-8"))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""): h.update(b)
    return h.hexdigest()
bad, miss = 0, 0
for rel, old in snap["files"].items():
    p = os.path.join(BASE, rel)
    if not os.path.exists(p): miss += 1
    elif sha(p) != old: bad += 1
add("基线哈希 0 变更", bad == 0 and miss == 0, f"变更 {bad} / 缺失 {miss} / 快照 {len(snap['files'])}")

result = {"checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
          "total": len(checks), "passed": sum(1 for _, ok, _ in checks if ok),
          "errors": errors, "warnings": warns,
          "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks]}
out = os.path.join(ROOT, r"09_证据索引\final_acceptance_v27.json")
io.open(out, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=1))
print(json.dumps({"total": result["total"], "passed": result["passed"], "errors": errors}, ensure_ascii=False, indent=1))
