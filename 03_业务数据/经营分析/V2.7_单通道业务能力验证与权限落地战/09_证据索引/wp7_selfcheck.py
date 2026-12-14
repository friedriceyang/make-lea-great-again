# -*- coding: utf-8 -*-
"""WP7 交付物自检：行数、编号连续、外键溯源、枚举合法、虚构扫描、基线哈希 0 变更。
Python 3.13 仅标准库；CSV utf-8-sig；输出 wp7_selfcheck.json。"""
import csv, io, os, re, json, hashlib, collections, datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.7_单通道业务能力验证与权限落地战"
OUT = os.path.join(ROOT, "07_解锁进度复盘")
IDX = os.path.join(ROOT, "09_证据索引")
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
SNAP = os.path.join(IDX, "baseline_hash_snapshot.json")

HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战"]

ALLOW_DONE = {"未开始", "准备中", "待核验", "待审批", "待授权", "已完成", "阻断"}
ALLOW_PRIO = {"P1", "P2", "P3"}

# 已知编号域（V2.7 号段）
KNOWN = {
    "PER-V27": set(range(1, 14)),
    "BLK-V27": set(range(1, 23)),
    "REQ-V27": set(range(1, 9)),
    "REC-V27": set(range(1, 17)),
    "EV-V27": set(range(1, 26)),
    "SUP-V27": set(range(1, 14)),
    "SUP-T27": set(range(1, 11)),
    "CH-V27": set(range(1, 12)),
    "CHK-V27": set(range(1, 25)),
    "TASK-V27": {1},
}
CODE_RE = re.compile(r"((?:PER|BLK|REQ|REC|EV|SUP-T27|SUP|CH|CHK|TASK)-V27)-(\d{3})")

def read_csv(rel):
    p = os.path.join(OUT, rel)
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f)), p

def has_bom(p):
    with open(p, "rb") as f:
        return f.read(3) == b"\xef\xbb\xbf"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

checks = []
def add(item, passed, detail=""):
    checks.append({"item": item, "passed": bool(passed), "detail": detail})

# ---- A 表 ----
A, ap = read_csv("A_V2.7解锁进度表.csv")
add("A 文件存在", os.path.exists(ap), ap)
add("A UTF-8 BOM", has_bom(ap))
add("A 行数=62", len(A) == 62, f"rows={len(A)}")

a_ids = [r["编号"] for r in A]
# 段内连续：WP1-01..14, WP2-01..09, WP3-01..08, WP4-01..13, WP5-01..11, WP6-01..07
seg_expect = {
    "WP1": range(1, 15), "WP2": range(1, 10), "WP3": range(1, 9),
    "WP4": range(1, 14), "WP5": range(1, 12), "WP6": range(1, 8),
}
seg_actual = collections.defaultdict(list)
for i in a_ids:
    m = re.match(r"(WP\d)-(\d{2})", i)
    if m:
        seg_actual[m.group(1)].append(int(m.group(2)))
seg_ok = True
seg_detail = {}
for seg, exp in seg_expect.items():
    exp_l = list(exp); act = sorted(seg_actual[seg])
    seg_detail[seg] = act
    if act != exp_l:
        seg_ok = False
add("A 编号分段连续无重复", seg_ok, json.dumps(seg_detail, ensure_ascii=False))

# 完成度枚举
bad_done = [r["编号"] for r in A if r["完成度"] not in ALLOW_DONE]
add("A 完成度枚举合法", not bad_done, f"非法={bad_done}")
add("A 完成度分布", True, json.dumps(dict(collections.Counter(r["完成度"] for r in A)), ensure_ascii=False))

# 外键溯源：阻断编号 / 证据文件 / 备注中出现的 V27 编号须在已知域内
dangling = []
for r in A:
    blob = " ".join([r["阻断编号"], r["证据文件"], r["备注"], r["任务项"], r["本轮实际状态"]])
    for pref, num in CODE_RE.findall(blob):
        n = int(num)
        if pref in KNOWN and n not in KNOWN[pref]:
            dangling.append((r["编号"], f"{pref}-{num}"))
add("A 外键编号溯源无悬空", not dangling, f"悬空={dangling}")

# 阻断编号非空核对：除内部标注/归集类行外，受限行应带阻断或权限编号
# ---- C 表 ----
C, cp = read_csv("C_下一步任务优先级.csv")
add("C 文件存在", os.path.exists(cp), cp)
add("C UTF-8 BOM", has_bom(cp))
add("C 行数=15", len(C) == 15, f"rows={len(C)}")
c_ids = [r["编号"] for r in C]
c_expect = [f"WP7-{i:02d}" for i in range(1, 16)]
add("C 编号 WP7-01~15 连续", c_ids == c_expect, ",".join(c_ids))
bad_prio = [r["编号"] for r in C if r["优先级"] not in ALLOW_PRIO]
add("C 优先级枚举合法", not bad_prio, f"非法={bad_prio}")
add("C 优先级分布", True, json.dumps(dict(collections.Counter(r["优先级"] for r in C)), ensure_ascii=False))
c_dangling = []
for r in C:
    blob = " ".join([r["关联阻断"], r["任务"], r["前置条件"], r["验收标准"]])
    for pref, num in CODE_RE.findall(blob):
        n = int(num)
        if pref in KNOWN and n not in KNOWN[pref]:
            c_dangling.append((r["编号"], f"{pref}-{num}"))
add("C 外键编号溯源无悬空", not c_dangling, f"悬空={c_dangling}")

# ---- MD 文件存在 ----
for fn in ["B_阻断分析.md", "D_阶段复盘报告.md"]:
    add(f"{fn} 文件存在", os.path.exists(os.path.join(OUT, fn)))

# ---- 虚构扫描 ----
# 1) 状态列不得出现肯定性授权/核验/可供货结论
affirm_pat = re.compile(r"(已授权|已核验|可供货|审批已通过)")
hits = []
for r in A:
    for col in ["基线状态(V2.6)", "本轮实际状态", "完成度"]:
        v = r[col]
        # 允许否定/待核验语境；命中肯定词即记录人工复核
        if affirm_pat.search(v) and not re.search(r"(未|待|不|非|无)", v):
            hits.append((r["编号"], col, v))
add("A 状态列无未否定的肯定性授权/核验结论", not hits, f"命中={hits}")

# 2) 不得出现编造的凭证号/批复日期/审批人实值
voucher_pat = re.compile(r"(凭证号|批复日期|审批人)\s*[:：]\s*[^\s待指定，,；;]+")
v_hits = []
for fn in ["A_V2.7解锁进度表.csv", "C_下一步任务优先级.csv", "B_阻断分析.md", "D_阶段复盘报告.md"]:
    p = os.path.join(OUT, fn)
    txt = io.open(p, "r", encoding="utf-8-sig").read()
    for m in voucher_pat.finditer(txt):
        v_hits.append((fn, m.group(0)))
add("无编造凭证号/批复日期/审批人实值", not v_hits, f"命中={v_hits}")

# 3) 明文手机号脱敏扫描：07 交付物 + wp7_* 留痕文件，不得出现 11 位明文手机号
mobile_pat = re.compile(r"1[3-9]\d{9}")
scan_targets = [os.path.join(OUT, fn) for fn in
                ["A_V2.7解锁进度表.csv", "B_阻断分析.md", "C_下一步任务优先级.csv", "D_阶段复盘报告.md"]]
scan_targets += [os.path.join(IDX, fn) for fn in os.listdir(IDX) if fn.startswith("wp7_")]
m_hits = []
for p in scan_targets:
    if not os.path.isfile(p):
        continue
    txt = io.open(p, "r", encoding="utf-8-sig").read()
    for m in mobile_pat.finditer(txt):
        m_hits.append((os.path.basename(p), m.group(0)))
add("明文手机号扫描零命中", not m_hits, f"命中={m_hits}")

# 4) 扫描交付物中不得出现外部成交/反馈肯定结论词（在状态与结论字段）
deal_pat = re.compile(r"(已成交|客户已反馈|已下单|已回款|已签约)")
d_hits = []
for fn in ["A_V2.7解锁进度表.csv", "D_阶段复盘报告.md"]:
    p = os.path.join(OUT, fn)
    txt = io.open(p, "r", encoding="utf-8-sig").read()
    for m in deal_pat.finditer(txt):
        d_hits.append((fn, m.group(0)))
add("无外部成交/反馈肯定结论", not d_hits, f"命中={d_hits}")

# ---- 基线哈希 0 变更 ----
with io.open(SNAP, "r", encoding="utf-8") as f:
    snap = json.load(f)
files = snap["files"]
changed, missing, added = [], [], []
for rel, h0 in files.items():
    fp = os.path.join(BASE, rel)
    if not os.path.exists(fp):
        missing.append(rel); continue
    if sha(fp) != h0:
        changed.append(rel)
for d in HIST:
    root = os.path.join(BASE, d)
    if not os.path.isdir(root): continue
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".csv", ".json", ".md", ".py")):
                rel = os.path.relpath(os.path.join(dp, fn), BASE)
                if rel not in files:
                    added.append(rel)
add("基线快照文件数=386", len(files) == 386, f"files={len(files)}")
add("基线哈希 0 变更", not changed, f"changed={changed}")
add("基线文件无缺失", not missing, f"missing={missing}")
add("历史目录无新增文件", not added, f"added={added}")

# ---- 与 recon 锚点一致性抽查 ----
recon_p = os.path.join(IDX, "wp7_recon.json")
recon = json.load(io.open(recon_p, "r", encoding="utf-8"))
add("WP5 分类分布与基线锚点一致",
    recon["WP5"]["A_分类分布"] == {"待授权": 5, "待审批": 1, "待核验": 1, "禁止执行": 4},
    json.dumps(recon["WP5"]["A_分类分布"], ensure_ascii=False))
add("WP6 结论分布与基线锚点一致",
    recon["WP6"]["B_结论分布"] == {"满足": 1, "待核验": 13, "不满足": 2, "待审批": 7, "不适用": 1},
    json.dumps(recon["WP6"]["B_结论分布"], ensure_ascii=False))
add("WP3 申请状态全待申请",
    recon["WP3"]["A_申请状态分布"] == {"待申请": 8},
    json.dumps(recon["WP3"]["A_申请状态分布"], ensure_ascii=False))

errors = [c for c in checks if not c["passed"]]
result = {
    "自检时间": datetime.datetime.now().isoformat(timespec="seconds"),
    "战役": "V2.7 WP7 解锁进度复盘",
    "主责岗位": "06杨炒勺·销售复盘专员",
    "交付物": {
        "A": "07_解锁进度复盘\\A_V2.7解锁进度表.csv",
        "B": "07_解锁进度复盘\\B_阻断分析.md",
        "C": "07_解锁进度复盘\\C_下一步任务优先级.csv",
        "D": "07_解锁进度复盘\\D_阶段复盘报告.md",
    },
    "行数": {"A": len(A), "C": len(C)},
    "A_完成度分布": dict(collections.Counter(r["完成度"] for r in A)),
    "C_优先级分布": dict(collections.Counter(r["优先级"] for r in C)),
    "基线": {"快照文件": len(files), "变更": changed, "缺失": missing, "历史新增": added},
    "checks": checks,
    "errors": errors,
    "结论": "通过" if not errors else "不通过",
}
out = os.path.join(IDX, "wp7_selfcheck.json")
io.open(out, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=1))
print("结论:", result["结论"], "| 检查项:", len(checks), "| 失败:", len(errors))
print("A 完成度:", result["A_完成度分布"])
print("C 优先级:", result["C_优先级分布"])
print("基线:", result["基线"])
