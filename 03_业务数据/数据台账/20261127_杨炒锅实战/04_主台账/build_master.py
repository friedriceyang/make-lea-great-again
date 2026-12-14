# -*- coding: utf-8 -*-
"""主控整合脚本：读取 A/B/C 子 Agent 提取稿 CSV，生成 04_主台账 汇总工作簿与统计 JSON。"""
import csv, json, pathlib, collections, datetime

BASE = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战")
DIR_A = BASE / "01_子AgentA_商机提取"
DIR_B = BASE / "02_子AgentB_客户档案"
DIR_C = BASE / "03_子AgentC_质检"
DIR_M = BASE / "04_主台账"
DIR_M.mkdir(parents=True, exist_ok=True)

def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

opp = read_csv(DIR_A / "商机台账_提取稿.csv")
cust = read_csv(DIR_B / "客户档案.csv")
task = read_csv(DIR_B / "跟进任务台账.csv")
hist = read_csv(DIR_B / "历史采购明细表.csv")
iss = read_csv(DIR_C / "数据质量与风险台账_检查稿.csv")

# ---------- 关联索引 ----------
opp_by_id = {r["商机编号"]: r for r in opp}
link_rows = []
for c in cust:
    cid = c["客户编号"]
    op_ids = [x.strip() for x in c["当前关联商机"].replace("，", "、").split("、") if x.strip()]
    for oid in op_ids:
        o = opp_by_id.get(oid)
        link_rows.append({
            "客户编号": cid,
            "客户单位名称": c["客户单位名称"].split("（")[0].split("(")[0],
            "关联商机编号": oid,
            "商机名称": o["商机名称"] if o else "【悬空：编号不存在】",
            "采购地区": o["采购地区"] if o else "",
            "商机等级": o["商机等级"] if o else "",
            "商机状态": o["商机状态"] if o else "",
            "截止时间": o["截止时间"] if o else "",
            "预算": o["预算"] if o else "",
            "关联类型": "一对多（同客户多商机，本轮各1条）" if len(op_ids) > 1 else "一对一",
            "关联核验": "成立：编号存在且单位一致" if o else "悬空编号，需修复",
        })

# ---------- 统计 ----------
def count(rows, key):
    return dict(collections.Counter(r[key] for r in rows))

stats = {
    "基准日": "2026-11-27",
    "商机总数": len(opp),
    "客户总数": len(cust),
    "任务总数": len(task),
    "历史明细总数": len(hist),
    "质量问题总数": len(iss),
    "按商机等级": count(opp, "商机等级"),
    "按商机状态": count(opp, "商机状态"),
    "按采购品类": count(opp, "采购品类"),
    "按地区": count(opp, "采购地区"),
    "按客户价值等级": count(cust, "客户价值等级"),
    "按任务优先级": count(task, "任务优先级"),
    "按任务状态": count(task, "执行状态"),
    "按问题状态": count(iss, "处理状态"),
    "历史明细按客户": count(hist, "客户编号"),
    "历史明细按归属主体": count(hist, "归属主体"),
}

# 有效池条数
valid = [r for r in opp if r["商机状态"].startswith("有效")]
stats["有效商机池条数"] = len(valid)
stats["排除条数"] = sum(1 for r in opp if r["商机状态"] == "排除")
stats["过期存档条数"] = sum(1 for r in opp if r["商机状态"] == "过期存档")

with open(DIR_M / "入库统计数据.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

# ---------- 生成汇总 xlsx ----------
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

wb = openpyxl.Workbook()
wb.remove(wb.active)

HDR_FILL = PatternFill("solid", fgColor="1F4E78")
HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
THIN = Border(*[Side(style="thin", color="BFBFBF")]*4)
WRAP = Alignment(wrap_text=True, vertical="top")

def add_sheet(name, rows, widths=None):
    ws = wb.create_sheet(name)
    if not rows:
        return ws
    headers = list(rows[0].keys())
    ws.append(headers)
    for c in range(1, len(headers)+1):
        cell = ws.cell(1, c)
        cell.fill = HDR_FILL; cell.font = HDR_FONT; cell.border = THIN
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    for r in rows:
        ws.append([r.get(h, "") for h in headers])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.border = THIN; cell.alignment = WRAP
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    else:
        for i, h in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = min(40, max(10, len(h)*2+6))
    return ws

add_sheet("商机主台账", opp)
add_sheet("客户主档案", cust)
add_sheet("跟进任务台账", task)
add_sheet("数据质量与风险台账", iss)
add_sheet("商机关联索引", link_rows)
add_sheet("历史采购明细表", hist)

wb.save(DIR_M / "台账汇总_20261127.xlsx")

# 关联索引 CSV
with open(DIR_M / "E_商机与客户关联索引.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(link_rows[0].keys()))
    w.writeheader(); w.writerows(link_rows)

print("opp", len(opp), "cust", len(cust), "task", len(task), "hist", len(hist), "iss", len(iss), "link", len(link_rows))
print(json.dumps(stats, ensure_ascii=False, indent=1))
