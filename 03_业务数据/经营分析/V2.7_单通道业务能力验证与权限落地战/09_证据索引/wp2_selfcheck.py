# -*- coding: utf-8 -*-
"""
WP2 自检：编号连续、枚举合法、外键可溯源、虚构扫描、基线哈希 0 变更。
输出 wp2_selfcheck.json（回执：路径、行数、核验状态、阻断原因）。
历史目录只读；本脚本仅读取并比对，不回写历史产物。
"""
import csv, io, os, re, json, hashlib, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V27 = os.path.join(BASE, r"V2.7_单通道业务能力验证与权限落地战")
WP2 = os.path.join(V27, r"02_客户主体核验")
IDX = os.path.join(V27, r"09_证据索引")
SNAP = os.path.join(IDX, "baseline_hash_snapshot.json")

HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战"]

TASK_STATUS = {"未开始", "准备中", "待核验", "待审批", "已授权", "执行中", "待回填", "已完成", "阻断", "已取消"}
ENTITY_STATUS = {"已核验", "待核验", "无法核验", "已阻断"}

findings = []  # (级别, 项, 说明)


def load_csv(name):
    with io.open(os.path.join(WP2, name), "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(cond, level, item, msg):
    if not cond:
        findings.append({"级别": level, "检查项": item, "说明": msg})


a = load_csv("A_0001主体核验任务.csv")
b = load_csv("B_四证核验清单.csv")
c = load_csv("C_主体证据索引.csv")

# 1) 编号连续
def serial(ids, prefix, width):
    nums = sorted(int(x.split("-")[-1]) for x in ids if x.startswith(prefix))
    return nums

ev_ids = [r["核验编号"] for r in a] + [r["核验编号"] for r in b] + [r["证据编号"] for r in c]
ev_nums = serial(ev_ids, "EV-V27-", 3)
check(ev_nums == list(range(1, len(ev_nums) + 1)), "致命", "EV 编号连续",
      f"EV-V27 编号不连续: {ev_nums}")
# WP2 不占用执行任务号段（归属 WP6）：A 表「任务编号」取值须与同行核验编号一致
task_match = all(r["任务编号"].strip() == r["核验编号"].strip() for r in a)
check(task_match, "致命", "任务编号与核验编号同行一致",
      "A 表存在任务编号≠同行核验编号的行")
task_codes = [r["任务编号"].strip() for r in a]
check(not any(t.startswith("TASK-V27-") for t in task_codes), "致命", "WP2 不占用执行任务号段",
      f"A 表残留执行任务号段: {[t for t in task_codes if t.startswith('TASK-V27-')]}")

# 阻断编号从 A/B 关联字段提取
blk_refs = set()
for r in a + b:
    for m in re.findall(r"BLK-V27-\d{3}", " ".join(r.values())):
        blk_refs.add(m)
blk_nums = sorted(int(x.split("-")[-1]) for x in blk_refs)
check(blk_nums == list(range(1, len(blk_nums) + 1)), "严重", "BLK 编号连续",
      f"BLK-V27 编号不连续: {blk_nums}")

# 2) 枚举合法
for r in a:
    check(r["任务状态"] in TASK_STATUS, "致命", "任务状态枚举", f"{r['核验编号']} 任务状态={r['任务状态']}")
    check(r["核验状态"] in ENTITY_STATUS, "致命", "核验状态枚举", f"{r['核验编号']} 核验状态={r['核验状态']}")
for r in b + c:
    check(r["核验状态"] in ENTITY_STATUS, "致命", "核验状态枚举", f"{r.get('核验编号') or r.get('证据编号')} 核验状态={r['核验状态']}")

# 3) 外键 contact_id 可溯源：必须存在于底座 dim_customer
with io.open(os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表\dim_customer.csv"),
             encoding="utf-8-sig", newline="") as f:
    dim_ids = {x["cust_id"].strip() for x in csv.DictReader(f)}
for r in a + b + c:
    cid = r["contact_id"].strip()
    check(cid in dim_ids, "致命", "contact_id 可溯源", f"{cid} 不在 dim_customer")
    check(cid == "CUST-V2-0001", "严重", "范围不扩客户", f"出现非 0001 客户: {cid}")

# 4) 证据来源路径可溯源（相对 BASE 的文件须存在）
rel_path_re = re.compile(r"V2\.\d[^\s；,，]*?\.csv|V2\.\d[^\s；,，]*?\.md")
all_rows = a + b + c
missing_paths = []
for r in all_rows:
    text = " ".join(r.values())
    for rel in rel_path_re.findall(text):
        rel = rel.strip("；，,")
        if not os.path.exists(os.path.join(BASE, rel)):
            missing_paths.append(rel)
check(not missing_paths, "严重", "证据来源路径存在", f"缺失路径: {sorted(set(missing_paths))}")

# 5) 虚构扫描
all_text = "\n".join(" ".join(r.values()) for r in all_rows)
for fn in os.listdir(WP2):
    if fn.endswith(".md"):
        all_text += "\n" + io.open(os.path.join(WP2, fn), encoding="utf-8").read()

# 5.0 WP2 本域不得残留执行任务号段编号（TASK-V27-### 归属 WP6）
idx_task = []
for fn in os.listdir(IDX):
    if fn.startswith("wp2_") and fn.endswith((".py", ".json")) and fn != "wp2_selfcheck.json":
        t = io.open(os.path.join(IDX, fn), encoding="utf-8").read()
        idx_task += re.findall(r"TASK-V27-\d{3}", t)
domain_task = re.findall(r"TASK-V27-\d{3}", all_text)
check(not domain_task and not idx_task, "致命", "WP2 域 TASK-V27 编号零命中",
      f"交付物残留: {domain_task}；索引脚本/JSON 残留: {idx_task}")

# 5.1 证件号（18 位身份证 / 18 位统一社会信用代码）
id_card = re.findall(r"\b\d{17}[\dXx]\b", all_text)
credit = re.findall(r"\b[0-9A-HJ-NPQRTUWXY]{18}\b", all_text)
check(not id_card, "致命", "证件号零命中", f"疑似身份证: {id_card}")
check(not credit, "致命", "信用代码零命中", f"疑似信用代码: {credit}")

# 5.2 11 位明文手机号不得在新交付物中复现（掩码除外）
phones = re.findall(r"(?<!\d)1[3-9]\d{9}(?!\d)", all_text)
check(not phones, "严重", "明文手机号零命中", f"疑似明文手机号: {phones}")

# 5.3 肯定性关系结论：关系词前不得为肯定判定（允许 不/未/不能/非/待 等否定或待核验语境）
affirm_rel = []
for sent in re.split(r"[；。\n]", all_text):
    for kw in ["本人", "法定代表人", "经办人", "采购联系人", "授权代表"]:
        if kw in sent:
            head = sent[:sent.index(kw)]
            if not re.search(r"(不|未|不能|不得|非|待|缺|无|区分|登记|补登|类别|证明|关系)", head):
                affirm_rel.append(sent.strip())
check(not affirm_rel, "致命", "肯定性关系结论零命中", f"待复核关系句: {affirm_rel}")

# 5.4 虚构全称：不得出现未经底座登记的单位全称结尾词（公司/集团/局/部/队/中心/院校）
unit_suffix = re.findall(r"[\u4e00-\u9fa5]{2,}(?:有限公司|集团有限公司|集团|管理局|税务局|武装部|部队|学院|大学|中心|医院|政府机关)", all_text)
check(not unit_suffix, "致命", "虚构全称零命中", f"疑似单位全称: {unit_suffix}")

# 5.5 不得出现已核验/已授权/可供货等肯定结论词作为本户状态（否定/红线语境豁免）
forbidden_concl = ["已核验主体", "已授权触达", "确认为本单位", "同一主体确认"]
neg_marker = re.compile(r"(非|不|未|无|不含|禁止|不得|待核验|阻断)")
hit = []
for sent in re.split(r"[；。\n]", all_text):
    for w in forbidden_concl:
        if w in sent:
            head = sent[:sent.index(w)]
            if not neg_marker.search(head):
                hit.append(sent.strip())
check(not hit, "致命", "肯定结论零命中", f"待复核句: {hit}")

# 6) 基线哈希 0 变更
snap = json.load(io.open(SNAP, encoding="utf-8"))
changed, missing = [], []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


current = {}
for d in HIST:
    root = os.path.join(BASE, d)
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".csv", ".json", ".md", ".py")):
                fp = os.path.join(dp, fn)
                current[os.path.relpath(fp, BASE)] = sha(fp)

for rel, old in snap["files"].items():
    if rel not in current:
        missing.append(rel)
    elif current[rel] != old:
        changed.append(rel)
extra = sorted(set(current) - set(snap["files"]))
check(not changed, "致命", "基线哈希 0 变更", f"变更文件: {changed}")
check(not missing, "严重", "基线文件无缺失", f"缺失文件: {missing}")

# 7) 回执汇总
recon = json.load(io.open(os.path.join(IDX, "wp2_recon.json"), encoding="utf-8"))
receipt = {
    "基准日": "2026-11-28",
    "目标contact_id": "CUST-V2-0001",
    "交付目录": WP2,
    "交付物": {
        "A_0001主体核验任务.csv": {"行数": len(a), "编号段": "EV-V27-001~009（任务编号列取值与同行核验编号一致；不占用执行任务号段）"},
        "B_四证核验清单.csv": {"行数": len(b), "编号段": "EV-V27-010~013"},
        "C_主体证据索引.csv": {"行数": len(c), "编号段": "EV-V27-014~025"},
        "D_核验结果或阻断报告.md": {"状态": "待核验 / 阻断"},
        "E_下一步核验条件.md": {"状态": "放行前置条件清单"},
    },
    "复算基线": recon["订单复算"],
    "核验状态": "待核验",
    "阻断编号": sorted(blk_refs),
    "阻断原因": [
        "主体全称/性质/标识/关系四项证据均缺，本环境无外部主体档案查询授权",
        "联系方式使用授权未审批（引用本户审批单全部待审批）",
        "同名归并组 V25-MG-161 待裁决",
        "2 笔无明细订单缺 JW 明细只读补拉授权",
        "原始导出快照/接口记录未留档，evidence_level=待核实",
    ],
    "基线比对": {"快照文件数": len(snap["files"]), "变更": len(changed), "缺失": len(missing), "新增历史目录文件": extra},
    "自检结论": "通过" if not findings else "不通过",
    "问题清单": findings,
}

with io.open(os.path.join(IDX, "wp2_selfcheck.json"), "w", encoding="utf-8") as f:
    json.dump(receipt, f, ensure_ascii=False, indent=1)

print("自检结论:", receipt["自检结论"])
print("A/B/C 行数:", len(a), len(b), len(c))
print("阻断:", sorted(blk_refs))
print("基线变更:", len(changed), "缺失:", len(missing), "新增:", len(extra))
for x in findings:
    print(" -", x["级别"], x["检查项"], x["说明"])
