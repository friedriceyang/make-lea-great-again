# -*- coding: utf-8 -*-
"""
WP2 自检：交付物行数、编号连续、枚举合法、外键可溯源、BOM、虚构扫描、基线哈希不变。
输出 08_证据索引/wp2_selfcheck.json；任一致命检查失败则退出码 1。
"""
import csv, io, os, re, json, hashlib, datetime, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V26 = os.path.join(BASE, r"V2.6_最小权限解锁与真实业务验证战")
OUT = os.path.join(V26, "02_客户主体核验")
IDX = os.path.join(V26, "08_证据索引")
DIM = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表\dim_customer.csv")
SNAP = os.path.join(IDX, "baseline_hash_snapshot.json")

VALID_STATUS = {"已核验", "待核验", "无法核验", "已阻断"}
VALID_VERDICT = {"待裁决", "存疑", "不得归并", "可关联待核验"}
VALID_ITEMS = {"单位名称", "主体性质", "主体标识及证据来源", "联系人与单位关系", "关联渠道",
               "历史订单关联", "证据有效性", "风险状态", "使用权限"}

def read_csv(p):
    with io.open(p, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

checks = []
def add(name, ok, detail):
    checks.append({"检查项": name, "通过": bool(ok), "说明": detail})

# 0. 交付物存在
files = {
    "A": os.path.join(OUT, "A_主体核验候选清单.csv"),
    "B": os.path.join(OUT, "B_主体核验证据清单.csv"),
    "C": os.path.join(OUT, "C_核验结果或阻断报告.md"),
    "D": os.path.join(OUT, "D_联系人关联裁决清单.csv"),
    "E": os.path.join(OUT, "E_主体核验操作手册.md"),
}
missing = [k for k, p in files.items() if not os.path.exists(p)]
add("交付物齐备（A/B/C/D/E）", not missing, f"缺失：{missing}" if missing else "五件交付物均存在")

dim_ids = {r["cust_id"] for r in read_csv(DIM)}
A = read_csv(files["A"]) if os.path.exists(files["A"]) else []
B = read_csv(files["B"]) if os.path.exists(files["B"]) else []
D = read_csv(files["D"]) if os.path.exists(files["D"]) else []

# 1. A 行数 ≤3
add("A 候选行数 ≤3", len(A) <= 3, f"A 行数={len(A)}（上限 3）")

# 2. A 编号连续 EV-V26-001 起
a_codes = [r["核验编号"] for r in A]
a_nums = [int(c.split("-")[-1]) for c in a_codes if re.fullmatch(r"EV-V26-\d{3}", c)]
a_continuous = a_codes == [f"EV-V26-{i:03d}" for i in range(1, len(A) + 1)] and len(a_nums) == len(A)
add("A 编号 EV-V26- 连续无重复", a_continuous and len(set(a_codes)) == len(a_codes),
    f"A 编号={a_codes}")

# 3. A 状态枚举 + 外键
bad_status = [r["核验编号"] for r in A if r["核验状态"] not in VALID_STATUS]
bad_fk = [r["contact_id"] for r in A if r["contact_id"] not in dim_ids]
add("A 核验状态枚举合法", not bad_status, f"非法状态：{bad_status}")
add("A contact_id 外键可溯源", not bad_fk, f"悬空外键：{bad_fk}")

# 4. B 结构：3 联系人 × 9 项
b_by_contact = collections.defaultdict(list)
for r in B:
    b_by_contact[r["contact_id"]].append(r)
b_items_ok = all(len(v) == 9 for v in b_by_contact.values()) and len(b_by_contact) == len(A)
add("B 证据行数=候选人数×9 项", b_items_ok,
    f"按联系人={ {k: len(v) for k, v in b_by_contact.items()} }")
bad_items = [(r["证据编号"], r["核验项"]) for r in B if r["核验项"] not in VALID_ITEMS]
add("B 核验项为冻结九项", not bad_items, f"非法核验项：{bad_items}")

# 5. B 编号唯一；锚点归属 A；外键
b_codes = [r["证据编号"] for r in B]
add("B 证据编号无重复", len(b_codes) == len(set(b_codes)), f"B 编号数={len(b_codes)} 唯一={len(set(b_codes))}")
a_anchors = {r["核验编号"]: r["contact_id"] for r in A}
bad_anchor = [r["证据编号"] for r in B if r["核验编号"] not in a_anchors]
add("B 核验编号锚定 A 候选", not bad_anchor, f"悬空锚点：{bad_anchor}")
bad_bfk = [r["contact_id"] for r in B if r["contact_id"] not in a_anchors.values()]
add("B contact_id 属于本轮候选", not bad_bfk, f"越界联系人：{bad_bfk}")
bad_bstatus = [r["证据编号"] for r in B if r["核验状态"] not in VALID_STATUS]
add("B 核验状态枚举合法", not bad_bstatus, f"非法状态：{bad_bstatus}")

# 6. D 裁决枚举 + 外键
bad_verdict = [r["裁决编号"] for r in D if r["裁决结论"] not in VALID_VERDICT]
add("D 裁决结论枚举合法", not bad_verdict, f"非法结论：{bad_verdict}")
bad_dfk = [r["contact_id"] for r in D if r["contact_id"] not in dim_ids]
add("D contact_id 外键可溯源", not bad_dfk, f"悬空外键：{bad_dfk}")
d_codes = [r["裁决编号"] for r in D]
add("D 裁决编号无重复", len(d_codes) == len(set(d_codes)), f"D 编号数={len(d_codes)}")

# 全局 EV-V26- 编号连续无重复（A/B/D 统一号段）
all_codes = a_codes + b_codes + d_codes
all_nums = [int(c.split("-")[-1]) for c in all_codes if re.fullmatch(r"EV-V26-\d{3}", c)]
global_continuous = (sorted(all_nums) == list(range(1, len(all_nums) + 1))
                      and len(set(all_codes)) == len(all_codes))
add("全局 EV-V26- 编号连续无重复", global_continuous,
    f"编号 {len(all_nums)} 个，区间 {min(all_nums):03d}–{max(all_nums):03d}")

# 7. CSV BOM
bom_bad = []
for k in ("A", "B", "D"):
    with open(files[k], "rb") as f:
        if f.read(3) != b"\xef\xbb\xbf":
            bom_bad.append(k)
add("CSV 均为 utf-8-sig BOM", not bom_bad, f"缺 BOM：{bom_bad}")

# 8. 虚构扫描：证件号/信用代码/肯定性关系结论/虚构单位全称
pat_id = re.compile(r"\d{17}[\dXx]")
pat_uscc = re.compile(r"[0-9A-HJ-NPQRTUWXY]{2}\d{6}[0-9A-HJ-NPQRTUWXY]{10}")
# 关系肯定性结论：排除否定/待核验语境
pat_rel = re.compile(r"(?<!未)(?<!无)(?<!不)(?<!非)(系|为|是)(本人|法定代表人|经办人|采购联系人|代收人)")
pat_org = re.compile(r"[一-龥]{2,}(公司|有限责任公司|股份有限公司|机关|事业单位|大队|支队|团|营|连|学校|医院)")
# 白名单：分类枚举/手册规则定义中的标签
WHITELIST_CTX = ("个人/企业/机关事业单位/部队/其他", "本人/法定代表人/经办人/采购联系人/代收",
                 "本人/法定代表人/经办人/采购联系人/代收人")

def scan_text(text, source):
    hits = []
    for m in pat_id.finditer(text):
        hits.append(("证件号疑似", m.group(0), source))
    for m in pat_uscc.finditer(text):
        hits.append(("信用代码疑似", m.group(0), source))
    for m in pat_rel.finditer(text):
        ctx = text[max(0, m.start()-12):m.end()+12]
        if not any(w in ctx for w in ("未登记", "待核验", "缺失", "不得", "不能", "不构成", "无证据", "登记")):
            hits.append(("关系肯定性结论", ctx, source))
    return hits

fictional = []
# A：单位名称列不允许出现机构后缀实值
for r in A:
    fictional += scan_text(r.get("单位名称(在档现状)", ""), "A")
    if pat_org.search(r.get("单位名称(在档现状)", "")):
        fictional.append(("虚构单位全称", pat_org.search(r["单位名称(在档现状)"]).group(0), "A"))
# B：九项证据文本（排除分类枚举白名单行）
for r in B:
    for col in ("现有证据", "证据有效性结论", "缺口"):
        t = r.get(col, "")
        for w in WHITELIST_CTX:
            t = t.replace(w, "")
        fictional += scan_text(t, f"B:{r['证据编号']}")
# C/E/D 全文
for k in ("C", "D", "E"):
    t = io.open(files[k], encoding="utf-8-sig").read()
    for w in WHITELIST_CTX:
        t = t.replace(w, "")
    fictional += scan_text(t, k)
add("虚构扫描零命中（证件号/信用代码/关系结论/单位全称）", not fictional,
    f"命中 {len(fictional)}：{fictional[:5]}")

# 9. 基线哈希不变
snap = json.load(io.open(SNAP, encoding="utf-8"))
hash_bad = []
for rel, old in snap["files"].items():
    fp = os.path.join(BASE, rel)
    if not os.path.exists(fp):
        hash_bad.append((rel, "文件缺失"))
    elif sha(fp) != old:
        hash_bad.append((rel, "哈希变更"))
add("历史基线文件哈希不变", not hash_bad, f"核对 {len(snap['files'])} 个基线文件；异常 {len(hash_bad)}")

# 10. 选择快照与 A 一致
sel_p = os.path.join(IDX, "wp2_selection.json")
sel = json.load(io.open(sel_p, encoding="utf-8")) if os.path.exists(sel_p) else {}
add("选择快照 TOP3 与 A 一致", sel.get("本轮候选") == [r["contact_id"] for r in A],
    f"快照={sel.get('本轮候选')}")

# 汇总
status_dist = collections.Counter(r["核验状态"] for r in A)
summary = {
    "checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "交付物行数": {"A": len(A), "B": len(B), "D": len(D)},
    "A 状态分布": dict(status_dist),
    "B 状态分布": dict(collections.Counter(r["核验状态"] for r in B)),
    "D 裁决分布": dict(collections.Counter(r["裁决结论"] for r in D)),
    "候选联系人": [r["contact_id"] for r in A],
    "待核验户": [r["contact_id"] for r in A if r["核验状态"] == "待核验"],
    "已阻断户": [r["contact_id"] for r in A if r["核验状态"] == "已阻断"],
    "阻断环节说明": "本环境无外部主体档案查询授权、无联系方式使用授权；3 户主体全称/性质/标识/关系证据均缺，归并组待裁决；记录保留待核验，阻断环节与解除条件见 C 报告第四节",
    "通过项": sum(1 for c in checks if c["通过"]),
    "失败项": sum(1 for c in checks if not c["通过"]),
}
result = {"summary": summary, "checks": checks}
io.open(os.path.join(IDX, "wp2_selfcheck.json"), "w", encoding="utf-8").write(
    json.dumps(result, ensure_ascii=False, indent=1))

# 完成回执：路径/行数/状态分布/阻断户与原因
receipt = {
    "战役": "V2.6 WP2 小范围客户主体核验",
    "基准日": "2026-11-28",
    "主责": "02杨炒粉·客户研究员（协同 05杨炒锅、03杨炒饼）",
    "交付物": {
        "A_主体核验候选清单.csv": os.path.relpath(files["A"], V26),
        "B_主体核验证据清单.csv": os.path.relpath(files["B"], V26),
        "C_核验结果或阻断报告.md": os.path.relpath(files["C"], V26),
        "D_联系人关联裁决清单.csv": os.path.relpath(files["D"], V26),
        "E_主体核验操作手册.md": os.path.relpath(files["E"], V26),
    },
    "行数": summary["交付物行数"],
    "核验状态分布": {"A": summary["A 状态分布"], "B": summary["B 状态分布"]},
    "裁决分布": summary["D 裁决分布"],
    "候选联系人": summary["候选联系人"],
    "阻断户与原因": [
        {
            "contact_id": r["contact_id"],
            "暂定名称": r["暂定名称"],
            "核验状态": r["核验状态"],
            "阻断原因": r["阻断原因"],
            "解除阻断条件": r["解除阻断条件"],
        } for r in A
    ],
    "自检": {"通过项": summary["通过项"], "失败项": summary["失败项"],
             "基线文件核对": len(snap["files"]), "基线异常": len(hash_bad)},
}
io.open(os.path.join(IDX, "wp2_receipt.json"), "w", encoding="utf-8").write(
    json.dumps(receipt, ensure_ascii=False, indent=1))

print(json.dumps(summary, ensure_ascii=False, indent=1))
for c in checks:
    print(("PASS" if c["通过"] else "FAIL"), c["检查项"], "-", c["说明"])
if summary["失败项"]:
    raise SystemExit(1)
