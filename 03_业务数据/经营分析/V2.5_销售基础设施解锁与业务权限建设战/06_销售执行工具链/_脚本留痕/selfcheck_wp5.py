# -*- coding: utf-8 -*-
# WP5 自检：BOM / 表头 / 条数 / 映射无遗漏 / 枚举合法 / 无虚构 / 模板示例标注 / 计数与路径
import csv, io, os, re, sys, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V25 = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战")
DIR = os.path.join(V25, "06_销售执行工具链")
K = os.path.join(DIR, "K_销售执行任务台账.csv")
L = os.path.join(DIR, "L_执行回执模板.csv")
LMD = os.path.join(DIR, "L_执行回执模板.md")
MMD = os.path.join(DIR, "M_执行工具能力评估.md")
G23 = os.path.join(BASE, r"V2.3_真实销售执行闭环战\06_执行追踪台账\G_V23执行追踪台账.csv")
H24 = os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\07_数据回填\H_V24回填台账.csv")

K_EXPECT = ["任务编号","客户编号","主体编号","联系人编号","商机编号","商品编号","任务来源",
    "任务类别","任务目标","责任人","优先级","前置条件","主体核验状态","供货核验状态",
    "审批状态","任务状态","执行动作","执行时间","执行人员","执行证据","客户反馈",
    "业务结果","回填状态","复盘结论","下一步任务","备注"]
L_EXPECT = ["回执编号","关联任务编号","客户编号","动作类型","执行人","计划执行时间",
    "实际执行时间","执行动作内容","客户反馈","反馈证据","结果结论","后续行动","记录人","记录日期","备注"]

ENUM = {
    "主体核验状态": {"已核验","待核验","无法核验","已阻断","不适用"},
    "供货核验状态": {"可供货","待核验","暂不可供","已阻断","不适用"},
    "审批状态": {"待审批","已授权","拒绝","已撤销","已过期","已执行","执行异常","不适用"},
    "任务状态": {"未开始","准备中","待核验","待审批","已授权","执行中","待回填","已完成","阻断","已取消"},
}

fails = []
def check(cond, msg):
    print(("[OK] " if cond else "[FAIL] ") + msg)
    if not cond:
        fails.append(msg)

# ---------- 读取 ----------
def read_rows(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))

raw = open(K, "rb").read()
bom = raw[:3] == b"\xef\xbb\xbf"
check(bom, "K 文件含 utf-8-sig BOM")

krows = read_rows(K)
check(krows[0] == K_EXPECT, f"K 表头 26 字段且与规格 4.11 一致（实读 {len(krows[0])} 列）")
check(len(krows)-1 == 24, f"K 数据 24 条（16+8），实读 {len(krows)-1} 条")

kd = list(csv.DictReader(io.open(K, "r", encoding="utf-8-sig", newline="")))

# 编号连续无重复
ids = [r["任务编号"] for r in kd]
expect_ids = [f"V25-TASK-{i:03d}" for i in range(1, 25)]
check(ids == expect_ids, "任务编号 V25-TASK-001~024 连续无重复")

# ---------- 映射无遗漏：溯源编号必须出现在备注 ----------
g23 = list(csv.DictReader(io.open(G23, "r", encoding="utf-8-sig", newline="")))
h24 = list(csv.DictReader(io.open(H24, "r", encoding="utf-8-sig", newline="")))
check(len(g23) == 16, f"V2.3 底座 16 条（实读 {len(g23)}）")
check(len(h24) == 8, f"V2.4 底座 8 条（实读 {len(h24)}）")

notes = " ".join(r["备注"] for r in kd)
miss = [r["任务编号"] for r in g23 if r["任务编号"] not in notes]
miss += [r["V24任务编号"] for r in h24 if r["V24任务编号"] not in notes]
check(not miss, f"V2.3/V2.4 原任务编号全部溯源入备注（缺失：{miss}）")

# 客户/商机/商品编号按原表回填抽查：V2.3 客户编号一致
g23_map = {r["任务编号"]: r for r in g23}
# K 前 16 条对应 V2.3
v23_k = kd[:16]
mismatch = []
for kr, gr in zip(v23_k, g23):
    if kr["客户编号"] != gr["客户编号"] or kr["商机编号"] != gr["商机编号"] or kr["商品编号"] != gr["商品编号"]:
        mismatch.append(kr["任务编号"])
check(not mismatch, f"V2.3 客户/商机/商品编号按原表回填（不一致：{mismatch}）")

# ---------- 枚举合法 ----------
for col, allowed in ENUM.items():
    bad = sorted({r[col] for r in kd if r[col] not in allowed})
    check(not bad, f"[{col}] 枚举合法（越界值：{bad}）")

# ---------- 无虚构执行/反馈/成交 ----------
fb_nonempty = [r["任务编号"] for r in kd if r["客户反馈"].strip()]
res_nonempty = [r["任务编号"] for r in kd if r["业务结果"].strip()]
check(not fb_nonempty, f"客户反馈全部留空（非空：{fb_nonempty}）")
check(not res_nonempty, f"业务结果全部留空，无成交（非空：{res_nonempty}）")

# 未执行任务（待审批）不得有执行时间/执行人员
unexec = [r for r in kd if r["任务状态"] == "待审批"]
bad_unexec = [r["任务编号"] for r in unexec if r["执行时间"].strip() or r["执行人员"].strip()]
check(not bad_unexec, f"待审批任务无执行时间/执行人（违规：{bad_unexec}）")

# 反馈/结果字段不得出现成交类关键词
banned = ["成交", "签约", "订单已", "报价元", "毛利", "已发货", "已签收"]
hits = []
for r in kd:
    for col in ("客户反馈", "业务结果"):
        for b in banned:
            if b in r[col]:
                hits.append((r["任务编号"], col, b))
check(not hits, f"反馈/结果无成交类虚构关键词（命中：{hits}）")

# 执行人员与执行时间配套：有人员必有时间
bad_pair = [r["任务编号"] for r in kd if bool(r["执行人员"].strip()) != bool(r["执行时间"].strip())]
check(not bad_pair, f"执行人员与执行时间配套（不一致：{bad_pair}）")

# ---------- L 模板 ----------
lrows = read_rows(L)
check(lrows[0] == L_EXPECT, f"L 表头 15 字段与规格 4.12 一致（实读 {len(lrows[0])} 列）")
check(len(lrows) == 2, f"L 仅表头 + 1 行示例（实读数据行 {len(lrows)-1}）")
ex = lrows[1]
exblob = " ".join(ex)
check("示例" in exblob and "非真实记录" in exblob, "L 示例行明确标注示例·非真实记录")
lraw = open(L, "rb").read()
check(lraw[:3] == b"\xef\xbb\xbf", "L 文件含 utf-8-sig BOM")

# ---------- 状态分布 ----------
dist = lambda col: dict(collections.Counter(r[col] for r in kd))
print("\n== K 台账状态分布 ==")
for col in ("任务状态", "审批状态", "主体核验状态", "供货核验状态", "回填状态"):
    print(f"  {col}: {dist(col)}")

# ---------- M 能力计数 ----------
mmd = io.open(MMD, "r", encoding="utf-8").read()
a = sorted(set(re.findall(r"\bA\d\b", mmd)))
b = sorted(set(re.findall(r"\bB\d\b", mmd)))
c = sorted(set(re.findall(r"\bC\d\b", mmd)))
print("\n== M 能力计数 ==")
print(f"  已具备 A 类：{len(a)} 项 {a}")
print(f"  不具备/未授权 B 类：{len(b)} 项 {b}")
print(f"  待授权 C 类：{len(c)} 组 {c}")
check(len(a) == 6, f"A 类 6 项（实 {len(a)}）")
check(len(b) == 9, f"B 类 9 项（实 {len(b)}）")
check(len(c) == 4, f"C 类 4 组（实 {len(c)}）")

# ---------- 产物路径 ----------
print("\n== 产物路径 ==")
for p in (K, L, LMD, MMD):
    print(f"  {'存在' if os.path.exists(p) else '缺失'}  {p}")
    if not os.path.exists(p):
        fails.append(f"产物缺失 {p}")

print("\n== 结论 ==")
if fails:
    print("自检未通过：", fails)
    sys.exit(1)
print("全部自检通过：24 条映射完整、枚举合法、无虚构执行/反馈/成交，模板示例已标注。")
