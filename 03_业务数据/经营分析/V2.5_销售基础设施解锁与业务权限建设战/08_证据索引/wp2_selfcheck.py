# -*- coding: utf-8 -*-
"""V2.5 WP2 自检：BOM/表头/编号连续/集合一致/计数对账/无虚构补拉。仅标准库。"""
import csv, io, os, json, collections, re

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.5_销售基础设施解锁与业务权限建设战"
TBL = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
D02 = os.path.join(ROOT, "02_数据补缺")
D03 = os.path.join(ROOT, "03_单位及品类主数据")

issues = []
def check(cond, msg):
    print(("PASS" if cond else "FAIL"), "-", msg)
    if not cond:
        issues.append(msg)

def read_csv(path):
    raw = open(path, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return bom, r[0], r[1:]

# ---- base recon ----
def read_dict(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

order = read_dict(os.path.join(TBL, "fact_order.csv"))
line = read_dict(os.path.join(TBL, "fact_order_line.csv"))
sku = read_dict(os.path.join(TBL, "dim_sku.csv"))
dq = read_dict(os.path.join(TBL, "fact_data_quality.csv"))

# base counts
valid = [r for r in order if r["deliver_status"] != "已取消"]
line_orders = {r["order_id"] for r in line}
missing_all = [r for r in order if r["order_id"] not in line_orders]
missing_valid = [r for r in valid if r["order_id"] not in line_orders]
base = {
    "order_total": len(order),
    "valid_total": len(valid),
    "line_total": len(line),
    "sku_total": len(sku),
    "order_date_empty": sum(1 for r in order if not r["order_date"].strip()),
    "cancel": sum(1 for r in order if r["deliver_status"] == "已取消"),
    "cancel_reason_empty": sum(1 for r in order if r["deliver_status"] == "已取消" and not r["cancel_reason"].strip()),
    "dup_rows": sum(v for v in collections.Counter(r["order_no_platform"] for r in order if r["order_no_platform"].strip()).values() if v > 1),
    "dup_groups": sum(1 for v in collections.Counter(r["order_no_platform"] for r in order if r["order_no_platform"].strip()).values() if v > 1),
    "pending": sum(1 for r in order if r["deliver_status"] == "待核实"),
    "line_unit_empty": sum(1 for r in line if not r["unit"].strip()),
    "sku_unit_empty": sum(1 for r in sku if not r["unit"].strip()),
    "missing_all": len(missing_all),
    "missing_valid": len(missing_valid),
}

# ---- 1. 补缺任务台账 ----
p = os.path.join(D02, "补缺任务台账.csv")
bom, header, rows = read_csv(p)
exp_h = ["补缺编号","原 issue_id","缺口对象","缺口现状","来源与可得性","授权要求","补数动作","责任岗位","优先级","质检复检方式","回执状态","完成状态","备注"]
check(bom, "台账 BOM(utf-8-sig)")
check(header == exp_h, "台账表头与规格 4.4 一致")
check(len(rows) == 12, f"台账行数=12（实得 {len(rows)}）")
ids = [r[0] for r in rows]
check(len(ids) == len(set(ids)), "台账编号无重复")
nums = [int(i.split("-")[-1]) for i in ids]
check(nums == list(range(1, 13)), "台账编号 V25-DATA-001~012 连续")
recv = collections.Counter(r[10] for r in rows)
comp = collections.Counter(r[11] for r in rows)
print("   回执状态:", dict(recv), "完成状态:", dict(comp))
check(recv.get("已补拉", 0) == 0, "无虚构「已补拉」回执")
check(comp.get("已完成", 0) == 0, "无虚构「已完成」状态")
# 台账覆盖 issue 关键词
blob = "\n".join("|".join(r) for r in rows)
for iss in ["ISS-V2-001","ISS-V2-002","ISS-V2-003","ISS-V2-004","ISS-V2-006","ISS-V2-007","ISS-V2-008","ISS-V2-009","ISS-V2-010"]:
    check(iss in blob, f"台账覆盖 {iss}")

# ---- 2. 授权清单 ----
p = os.path.join(D02, "数据源授权清单.csv")
bom, header, arows = read_csv(p)
exp_a = ["数据源","系统","对象范围","所需权限(只读/写入)","授权用途","当前授权状态","申请岗位","审批状态","证据要求","备注"]
check(bom, "授权清单 BOM")
check(header == exp_a, "授权清单表头一致")
check(len(arows) == 7, f"授权清单行数=7（实得 {len(arows)}）")
check(all(r[7] == "待审批" for r in arows), "授权清单审批状态均为待审批（无已授权虚构）")

# ---- 3. E 单位主数据 ----
p = os.path.join(D03, "E_单位主数据.csv")
bom, header, erows = read_csv(p)
exp_e = ["单位代码","标准单位名称","别名/原始取值","类别","换算基准","核验状态","来源","备注"]
check(bom, "E 表 BOM")
check(header == exp_e, "E 表表头与规格 4.5 一致")
line_u = {r["unit"].strip() for r in line if r["unit"].strip()}
sku_u = {r["unit"].strip() for r in sku if r["unit"].strip()}
base_units = line_u | sku_u
e_units = {r[2] for r in erows}
check(e_units == base_units, f"E 字典取值集合=底座出现集合（{len(base_units)}）")
check(len(erows) == len(base_units), f"E 条目数={len(base_units)}（实得 {len(erows)}）")
check(all(r[5] == "待核验" for r in erows), "E 表核验状态均为待核验（无已核验权威结论）")
ecodes = [r[0] for r in erows]
check(len(ecodes) == len(set(ecodes)), "E 单位代码无重复")

# ---- 4. F 品类主数据 ----
p = os.path.join(D03, "F_品类主数据.csv")
bom, header, frows = read_csv(p)
exp_f = ["品类编号","品类名称","上级品类","关键词规则","覆盖 SKU 数","核验状态","来源规则","备注"]
check(bom, "F 表 BOM")
check(header == exp_f, "F 表表头与规格 4.6 一致")
f_total = sum(int(r[4]) for r in frows)
check(f_total == base["sku_total"], f"F 覆盖 SKU 合计=dim_sku {base['sku_total']}（实得 {f_total}）")
check(all(r[5] == "规则待核验" for r in frows), "F 表核验状态均为规则待核验")
# 规则复算一致性：重新跑首匹配规则核对 C99 与总数
RULES = [
    ("C01", ["复印纸","打印纸","复写纸","草稿纸","电脑打印纸","针式打印纸"]),
    ("C02", ["相片纸","照片纸","相纸"]),
    ("C03", ["皮纹纸","封皮纸","封面纸","彩激纸","铜版纸","皮纹"]),
    ("C04", ["彩色复印纸","彩色纸","彩纸","手工折纸","折纸"]),
    ("C05", ["档案袋","档案盒","资料盒","文件盒","凭证盒","文件袋","档案"]),
    ("C06", ["签字笔","中性笔","圆珠笔","钢笔","铅笔","马克笔","白板笔","荧光笔","毛笔","笔芯","削笔机","削笔器","卷笔刀","笔"]),
    ("C07", ["收纳","文件夹","资料册","文件架","文件栏","抽屉柜","票夹","长尾夹","燕尾夹","票据夹","订书机","订书器","订书钉","胶装本","笔记本","记事本","记录本","便签","回形针","大头针","剪刀","胶水","胶棒","胶带","证书"]),
    ("C08", ["硒鼓","墨盒","粉盒","碳粉","墨粉","粉仓","墨仓","鼓组件"]),
    ("C09", ["网线","配线架","模块条","科隆","水晶头","电话线","咪线","话筒线","线缆","电缆","光纤","插排","插座","插线板","电源线","连接线","转接头","转换器"]),
    ("C10", ["螺丝刀","扳手","钳子","铁锤","榔头","焊台","烙铁","钻头","批头","螺丝","卷尺","美工刀","电钻","冲击钻","除锈机","打磨机","吊装链","索具","工具"]),
    ("C11", ["手套","毛巾","抹布","擦车巾","纸巾","卫生纸","抽纸","卷纸","湿巾","垃圾袋","清洁","刷子","拖把","扫把","簸箕","洁厕","洗手液","洗衣液","洗洁精","皂","擦手纸","洗碗","钢丝球","苍蝇拍","喷雾器","防护套","头盔","盾牌","安全帽","反光"]),
    ("C12", ["货架","置物架","会议桌","餐桌","圆桌","桌子","椅子","凳子","马扎","衣架","工作台","文件柜","保密柜","保险柜","储物架","置物"]),
    ("C13", ["平板灯","吊灯","台灯","灯带","灯笼","探照灯","塔吊灯","照明灯","面板灯","景观灯","麦穗灯","灯"]),
    ("C14", ["碗","骨碟","碟","汤盆","餐盒","饭盒","水杯","茶杯","筷子","筷","餐炉","布菲炉","份数盒","餐具","绞肉机","和面机","搅面机","保温炉"]),
    ("C15", ["钢管","铁丝","钢丝","钢丝绳","绳索","安全绳","链条","钢材","方管","圆管","栅栏","防护栏","防盗窗","纱窗","砂纸","地坪漆","挂钩","吊环","吊钩","板材","钛合金板"]),
    ("C16", ["模拟雷","训练弹","指北针","罗盘","羽毛球","篮球架","健身","护具","发令","模拟训练"]),
    ("C17", ["冰箱","录像机","交换机","机柜","报警器","烟感","电子秤","台秤","洗鞋机","烘鞋机","电机","电池","榨汁","搅拌机"]),
]
def classify(name):
    n = name.lower()
    for code, kws in RULES:
        for kw in kws:
            if kw.lower() in n:
                return code
    return "C99"
recalc = collections.Counter(classify(r["sku_name"]) for r in sku)
fmap = {r[0]: int(r[4]) for r in frows}
match = all(fmap[c] == recalc[c] for c in fmap)
check(match, "F 各类覆盖 SKU 数与规则复算一致")
check(fmap.get("C99") == recalc["C99"], f"C99 其他待分类={recalc['C99']}")

# ---- 5. 缺口计数对 DQ ----
dq_map = {r["issue_id"]: int(r["error_count"]) for r in dq}
check(base["order_date_empty"] == dq_map["ISS-V2-001"] == 1, "ISS-001 空日期=1 对得上")
check(base["missing_all"] == dq_map["ISS-V2-002"] == 2150, "ISS-002 全口径缺明细=2150 对得上")
check(base["missing_valid"] == 2044, "有效口径缺明细=2044（规格锚点）")
check(base["cancel_reason_empty"] == dq_map["ISS-V2-003"] == 127, "ISS-003 取消原因空=127 对得上")
check(base["pending"] == dq_map["ISS-V2-007"] == 8, "ISS-007 state=60=8 对得上")
check(base["dup_rows"] == dq_map["ISS-V2-006"] == 80, "ISS-006 重复行=80 对得上")
check(base["line_unit_empty"] == dq_map["ISS-V2-009"] == 7054, "ISS-009 行单位空=7054 对得上")
check(dq_map["ISS-V2-010"] == 125, "ISS-010 finishFlag=125（DQ 登记，JW75/JD50）")
check(base["sku_unit_empty"] == 4463, "SKU 单位空=4463（V2.1 锚点）")

# ---- 6. 产物清单 ----
art = [
    os.path.join(D02, "补缺任务台账.csv"),
    os.path.join(D02, "数据源授权清单.csv"),
    os.path.join(D02, "JW明细补拉阻断报告.md"),
    os.path.join(D02, "JD分页缺口阻断报告.md"),
    os.path.join(D02, "D_真实业务数据补缺成果.md"),
    os.path.join(D03, "E_单位主数据.csv"),
    os.path.join(D03, "F_品类主数据.csv"),
]
for a in art:
    check(os.path.exists(a), f"产物存在: {os.path.basename(a)}")

print("\n===== 自检回执 =====")
print("台账行数:", len(rows), "| 授权清单:", len(arows), "| E:", len(erows), "| F:", len(frows))
print("回执状态:", dict(recv))
print("阻断条数:", recv.get("阻断", 0), "| 待授权:", recv.get("待授权", 0), "| 待核验:", recv.get("待核验", 0))
print("底座复算:", json.dumps(base, ensure_ascii=False))
print("问题数:", len(issues))
if issues:
    for i in issues: print(" -", i)
    raise SystemExit(1)
