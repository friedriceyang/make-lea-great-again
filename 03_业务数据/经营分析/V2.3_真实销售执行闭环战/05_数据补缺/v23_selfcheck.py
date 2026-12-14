# -*- coding: utf-8 -*-
"""V2.3 交付物自检：表头/BOM/行数/编号连续无重复/枚举合法/状态分布。仅标准库。"""
import csv, io, os, json, re
from collections import Counter

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.3_真实销售执行闭环战"
FILES = {
    "D": os.path.join(ROOT, "05_数据补缺", "D_P1数据补缺任务清单.csv"),
    "G": os.path.join(ROOT, "06_执行追踪台账", "G_V23执行追踪台账.csv"),
    "H": os.path.join(ROOT, "07_审批记录", "H_审批清单.csv"),
}

SPEC = {
    "D": ["补缺编号", "原 issue_id", "缺失字段/对象", "缺口现状", "来源与可得性", "授权要求",
          "补数动作", "责任岗位", "优先级", "质检复检方式", "回执状态", "完成状态", "备注"],
    "G": ["任务编号", "原任务编号", "客户编号", "客户名称", "商机编号", "商品编号", "任务来源",
          "任务类别", "优先级", "任务目标", "执行责任人", "任务状态", "客户主体状态",
          "前置核验状态", "审批状态", "执行动作", "执行日期", "执行证据", "客户反馈",
          "任务结果", "回填状态", "复盘结论", "下一步任务", "备注"],
    "H": ["审批编号", "关联任务编号", "申请人岗位", "动作类型", "具体对象", "范围", "执行人",
          "期限", "证据要求", "审批状态", "审批意见", "审批日期"],
}

ENUM = {
    "G_任务状态": {"未开始", "准备中", "待审批", "已授权", "执行中", "待核验", "阻断", "已完成", "已取消"},
    "G_前置核验状态": {"已核验", "待核验", "无法核验", "已阻断"},
    "G_审批状态": {"待审批", "已授权", "已驳回", "不适用"},
    "H_动作类型": {"外呼", "邮件短信微信", "报价", "投标", "付款", "供货承诺", "价格承诺", "改外部系统", "其他"},
    "H_审批状态": {"待审批", "已授权", "已驳回", "不适用"},
    "D_回执状态": {"待处理", "待核验"},
    "D_完成状态": {"未开始"},
    "优先级": {"P1", "P2", "P3"},
}

report = {"校验": [], "结果": {}}


def check(cond, msg):
    report["校验"].append({"项": msg, "通过": bool(cond)})
    return cond


def read_bom_csv(path):
    raw = open(path, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    text = raw.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))
    return bom, rows


for key, path in FILES.items():
    check(os.path.exists(path), f"{key} 文件存在: {path}")
    bom, rows = read_bom_csv(path)
    check(bom, f"{key} UTF-8 BOM")
    header, data = rows[0], rows[1:]
    check(header == SPEC[key], f"{key} 表头与规格一致（{len(header)} 列）")
    check(len(header) == len(SPEC[key]), f"{key} 列数 {len(header)} = 规格 {len(SPEC[key])}")
    report["结果"][key] = {"行数": len(data), "列数": len(header), "表头": header}

# D 校验
_, d_rows = read_bom_csv(FILES["D"])
d_head, d_data = d_rows[0], d_rows[1:]
d_ids = [r[0] for r in d_data]
check(d_ids == [f"V23-D-{i:03d}" for i in range(1, len(d_ids) + 1)], "D 编号连续无重复")
check(len(set(d_ids)) == len(d_ids), "D 编号无重复")
for r in d_data:
    check(r[10] in ENUM["D_回执状态"], f"D {r[0]} 回执状态合法: {r[10]}")
    check(r[11] in ENUM["D_完成状态"], f"D {r[0]} 完成状态合法: {r[11]}")
    check(r[8] in ENUM["优先级"], f"D {r[0]} 优先级合法: {r[8]}")
report["结果"]["D"]["回执状态分布"] = Counter(r[10] for r in d_data)
report["结果"]["D"]["完成状态分布"] = Counter(r[11] for r in d_data)

# G 校验
_, g_rows = read_bom_csv(FILES["G"])
g_head, g_data = g_rows[0], g_rows[1:]
g_ids = [r[0] for r in g_data]
check(g_ids == [f"V23-TASK-{i:03d}" for i in range(1, len(g_ids) + 1)], "G 编号连续无重复")
check(len(set(g_ids)) == len(g_ids), "G 编号无重复")
idx = {name: i for i, name in enumerate(g_head)}
for r in g_data:
    check(r[idx["任务状态"]] in ENUM["G_任务状态"], f"G {r[0]} 任务状态合法: {r[idx['任务状态']]}")
    check(r[idx["前置核验状态"]] in ENUM["G_前置核验状态"], f"G {r[0]} 前置核验合法: {r[idx['前置核验状态']]}")
    check(r[idx["审批状态"]] in ENUM["G_审批状态"], f"G {r[0]} 审批状态合法: {r[idx['审批状态']]}")
    check(r[idx["优先级"]] in ENUM["优先级"], f"G {r[0]} 优先级合法: {r[idx['优先级']]}")
    check(r[idx["审批状态"]] != "已授权", f"G {r[0]} 未出现已授权")
report["结果"]["G"]["任务状态分布"] = Counter(r[idx["任务状态"]] for r in g_data)
report["结果"]["G"]["审批状态分布"] = Counter(r[idx["审批状态"]] for r in g_data)
report["结果"]["G"]["前置核验状态分布"] = Counter(r[idx["前置核验状态"]] for r in g_data)

# H 校验
_, h_rows = read_bom_csv(FILES["H"])
h_head, h_data = h_rows[0], h_rows[1:]
h_ids = [r[0] for r in h_data]
check(h_ids == [f"V23-APR-{i:03d}" for i in range(1, len(h_ids) + 1)], "H 编号连续无重复")
check(len(set(h_ids)) == len(h_ids), "H 编号无重复")
hidx = {name: i for i, name in enumerate(h_head)}
h_types = set()
for r in h_data:
    check(r[hidx["动作类型"]] in ENUM["H_动作类型"], f"H {r[0]} 动作类型合法: {r[hidx['动作类型']]}")
    check(r[hidx["审批状态"]] in ENUM["H_审批状态"], f"H {r[0]} 审批状态合法: {r[hidx['审批状态']]}")
    check(r[hidx["审批状态"]] == "待审批", f"H {r[0]} 审批状态=待审批")
    check(r[hidx["审批意见"]] == "" and r[hidx["审批日期"]] == "", f"H {r[0]} 意见/日期留空")
    h_types.add(r[hidx["动作类型"]])
check(h_types == ENUM["H_动作类型"], f"H 动作类型覆盖全枚举（{len(h_types)}/9）")
report["结果"]["H"]["审批状态分布"] = Counter(r[hidx["审批状态"]] for r in h_data)
report["结果"]["H"]["动作类型覆盖"] = sorted(h_types)

# 序列化 Counter
def conv(o):
    if isinstance(o, Counter):
        return dict(o)
    return str(o)

out = os.path.join(ROOT, "05_数据补缺", "v23_selfcheck.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2, default=conv)

failed = [c for c in report["校验"] if not c["通过"]]
print("校验项:", len(report["校验"]), "失败:", len(failed))
for c in report["校验"]:
    if not c["通过"]:
        print("FAIL:", c["项"])
print(json.dumps(report["结果"], ensure_ascii=False, indent=2, default=conv))
