# -*- coding: utf-8 -*-
"""
05杨炒锅·子AgentA 商机台账提取稿构建脚本
读取 opp_data.json，生成 商机台账_提取稿.xlsx 与 商机台账_提取稿.csv（utf-8-sig）。
固定表头、单行追加，支持后续继续追加新行。
"""
import json
import csv
import os
import sys
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_JSON = os.path.join(BASE_DIR, "opp_data.json")
XLSX_OUT = os.path.join(BASE_DIR, "商机台账_提取稿.xlsx")
CSV_OUT = os.path.join(BASE_DIR, "商机台账_提取稿.csv")

MAIN_COLS = [
    "商机编号", "商机名称", "采购单位", "采购地区", "来源渠道", "来源链接",
    "公告日期", "截止时间", "预算", "采购品类", "商机等级", "商机状态",
    "采购方式", "关键资格条件", "当前负责人", "下一步行动", "行动期限",
    "风险", "信息核验状态", "最后更新时间",
]
SUPP_COLS = [
    "项目编号", "代理机构", "数量/标包", "证据等级",
    "公告公开联系方式", "上游来源文件路径",
]
HEADERS = MAIN_COLS + SUPP_COLS

STATUS_FILL = {
    "有效-优先跟进": "C6EFCE",
    "有效-跟踪核实": "FFF2CC",
    "有效-潜在观察": "DDEBF7",
    "排除": "F2F2F2",
    "过期存档": "E7E6E6",
}
GRADE_FONT = {"A": "FF0000", "B": "BF8F00", "C": "2E75B6", "D": "808080", "E": "808080"}


def load_records():
    with open(DATA_JSON, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload["records"], payload.get("base_source_dir", "")


def self_check(records):
    errors = []
    ids = [r["商机编号"] for r in records]
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        errors.append(f"商机编号重复: {dup}")
    if len(records) != 28:
        errors.append(f"记录数={len(records)}，预期28")
    # 编号连续性
    expected = [f"OP-20261127-{i:03d}" for i in range(1, 29)]
    if ids != expected:
        errors.append("编号顺序/连续性不符预期")
    # 状态与等级一致性
    for r in records:
        g, s = r["商机等级"], r["商机状态"]
        if g == "D" and s != "排除":
            errors.append(f"{r['商机编号']} D级状态应为排除")
        if g == "E" and s != "过期存档":
            errors.append(f"{r['商机编号']} E级状态应为过期存档")
        if g in ("A", "B", "C") and s in ("排除", "过期存档"):
            errors.append(f"{r['商机编号']} {g}级误入排除/过期池")
        # 缺失主列检查
        for c in MAIN_COLS:
            if not str(r.get(c, "")).strip():
                errors.append(f"{r['商机编号']} 主列缺失: {c}")
    # 截止时间与公告日期先后粗检（仅对可解析 YYYY-MM-DD 的）
    import re
    for r in records:
        d = r["公告日期"][:10]
        dl = r["截止时间"][:10]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", dl):
            if dl < d:
                errors.append(f"{r['商机编号']} 截止时间早于公告日期: {d} -> {dl}")
    return errors


def write_csv(records):
    with open(CSV_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS, extrasaction="ignore")
        w.writeheader()
        for r in records:
            w.writerow({k: r.get(k, "") for k in HEADERS})


def write_xlsx(records):
    wb = Workbook()
    ws = wb.active
    ws.title = "商机台账"

    header_font = Font(bold=True, color="FFFFFF", size=10)
    header_fill = PatternFill("solid", fgColor="305496")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")

    for c, h in enumerate(HEADERS, start=1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = border

    for ri, r in enumerate(records, start=2):
        for ci, h in enumerate(HEADERS, start=1):
            cell = ws.cell(row=ri, column=ci, value=r.get(h, ""))
            cell.alignment = wrap
            cell.border = border
            cell.font = Font(size=10)
        # 状态底色
        status = r["商机状态"]
        if status in STATUS_FILL:
            ws.cell(row=ri, column=HEADERS.index("商机状态") + 1).fill = PatternFill(
                "solid", fgColor=STATUS_FILL[status]
            )
        # 等级字体色
        grade = r["商机等级"]
        if grade in GRADE_FONT:
            gc = ws.cell(row=ri, column=HEADERS.index("商机等级") + 1)
            gc.font = Font(size=10, bold=True, color=GRADE_FONT[grade])

    # 冻结表头
    ws.freeze_panes = "C2"

    # 列宽（按内容长度自适应，设上下限）
    width_map = {
        "商机编号": 18, "商机名称": 42, "采购单位": 30, "采购地区": 12,
        "来源渠道": 22, "来源链接": 40, "公告日期": 16, "截止时间": 24,
        "预算": 22, "采购品类": 24, "商机等级": 8, "商机状态": 14,
        "采购方式": 16, "关键资格条件": 36, "当前负责人": 16, "下一步行动": 44,
        "行动期限": 24, "风险": 34, "信息核验状态": 16, "最后更新时间": 12,
        "项目编号": 20, "代理机构": 22, "数量/标包": 26, "证据等级": 24,
        "公告公开联系方式": 30, "上游来源文件路径": 34,
    }
    for ci, h in enumerate(HEADERS, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = width_map.get(h, 16)

    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{len(records)+1}"
    wb.save(XLSX_OUT)


def main():
    records, base_dir = load_records()
    errors = self_check(records)
    write_csv(records)
    write_xlsx(records)

    grade_counter = Counter(r["商机等级"] for r in records)
    status_counter = Counter(r["商机状态"] for r in records)
    print(f"记录数: {len(records)}")
    print(f"等级分布: {dict(grade_counter)}")
    print(f"状态分布: {dict(status_counter)}")
    print(f"CSV: {CSV_OUT}")
    print(f"XLSX: {XLSX_OUT}")
    if errors:
        print("=== 自检问题 ===")
        for e in errors:
            print("- " + e)
        sys.exit(1)
    print("自检通过：编号唯一连续、D/E 未混入有效池、主列无缺失、日期先后无颠倒。")


if __name__ == "__main__":
    main()
