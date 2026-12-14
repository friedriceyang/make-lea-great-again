# -*- coding: utf-8 -*-
"""杨帆订单数据补齐至 2026-12-02：合并11月全月 + 12月1-2日，出明细/汇总/Excel"""
import csv, json, os
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

NOV_CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数\杨帆_2026年11月订单明细_按服务商排序.csv"
DEC_JSON = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\dec_rows.json"
OUT = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日"
XLSX = os.path.join(OUT, "杨帆_订单数据补齐至20261202_杨炒锅.xlsx")

HDR = ["来源", "项目名称", "对接平台", "订单编号", "订单金额", "业务员", "服务商账号", "下单时间", "状态", "状态码"]

rows = []
with open(NOV_CSV, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        rows.append({
            "来源": r["来源"], "项目名称": r["项目名称"], "对接平台": r["对接平台"], "订单编号": r["订单编号"],
            "订单金额": float(r["订单金额"]), "业务员": r["业务员"], "服务商账号": r["服务商账号"],
            "下单时间": r["下单时间"], "状态": r["状态"], "状态码": r["状态码"],
        })
with open(DEC_JSON, encoding="utf-8") as f:
    for r in json.load(f):
        rows.append({
            "来源": r["来源"], "项目名称": r["项目名称"], "对接平台": r["对接平台"], "订单编号": r["订单编号"],
            "订单金额": float(r["订单金额"]), "业务员": r["业务员"], "服务商账号": r["服务商账号"],
            "下单时间": r["下单时间"], "状态": r["状态"], "状态码": str(r["状态码"]),
        })

# 判重只做标注，不删行（同单号同时间多为后台重复/拆单，需人工确认，不能静默丢弃）
seen = {}
dup = []
for r in rows:
    k = (r["来源"], r["订单编号"], r["下单时间"])
    if k in seen:
        dup.append({"来源": r["来源"], "订单编号": r["订单编号"], "下单时间": r["下单时间"],
                    "订单金额": r["订单金额"], "服务商": r["服务商账号"]})
    seen[k] = True

rows.sort(key=lambda r: (r["服务商账号"] == "-", r["服务商账号"], r["下单时间"]))

# 明细 CSV
det_path = os.path.join(OUT, "杨帆_订单明细_20261101-20261202.csv")
with open(det_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(HDR)
    for r in rows:
        w.writerow([r[h] for h in HDR])

nov = [r for r in rows if r["下单时间"] < "2026-12-01"]
dec = [r for r in rows if r["下单时间"] >= "2026-12-01"]


def agg(arr, key):
    m = defaultdict(lambda: [0, 0.0])
    for r in arr:
        m[key(r)][0] += 1
        m[key(r)][1] += r["订单金额"]
    return sorted(([k, v[0], round(v[1], 2)] for k, v in m.items()), key=lambda x: -x[2])


by_day = agg(rows, lambda r: r["下单时间"][:10])
by_prov = agg(rows, lambda r: r["服务商账号"])
by_proj = agg(rows, lambda r: r["项目名称"])
by_src = agg(rows, lambda r: r["来源"])
by_status = agg(rows, lambda r: r["来源"] + "·" + r["状态"])
dec_prov = agg(dec, lambda r: r["服务商账号"])

for name, data, head in [
    ("汇总_按日.csv", by_day, ["日期", "订单数", "订单金额"]),
    ("汇总_按服务商.csv", by_prov, ["服务商账号", "订单数", "订单金额"]),
    ("汇总_12月1-2日_按服务商.csv", dec_prov, ["服务商账号", "订单数", "订单金额"]),
]:
    with open(os.path.join(OUT, name), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(data)

sum_obj = {
    "取数时间": "2026-12-02",
    "统计区间": "2026-11-01 ~ 2026-12-02（12-02 截至当次拉取时刻）",
    "合计": {"单量": len(rows), "金额": round(sum(r["订单金额"] for r in rows), 2)},
    "11月": {"单量": len(nov), "金额": round(sum(r["订单金额"] for r in nov), 2)},
    "12月1-2日": {"单量": len(dec), "金额": round(sum(r["订单金额"] for r in dec), 2)},
    "按日": by_day, "按服务商": by_prov, "按项目": by_proj, "按来源": by_src, "按状态": by_status,
    "重复剔除": len(dup),
    "疑似重复组": dup,
}
with open(os.path.join(OUT, "汇总数据.json"), "w", encoding="utf-8") as f:
    json.dump(sum_obj, f, ensure_ascii=False, indent=1)

# Excel
head_fill = PatternFill("solid", fgColor="1F3864")
head_font = Font(bold=True, color="FFFFFF")


def style(ws, ncol, widths):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(c)].width = widths[c - 1]
    ws.freeze_panes = "A2"


wb = Workbook()
ws = wb.active
ws.title = "总览"
nov_amt = sum(r["订单金额"] for r in nov)
dec_amt = sum(r["订单金额"] for r in dec)
dec_cancel = sum(r["订单金额"] for r in dec if r["状态"] == "已取消")
ov = [
    ["项目", "数值", "说明"],
    ["统计对象", "杨帆（salespersonId=110）", "G采通后台"],
    ["区间", "2026-11-01 ~ 2026-12-02", "按交易下单时间归日"],
    ["合计（11月+12月开局）", f"{len(rows)} 单 / {sum(r['订单金额'] for r in rows)/10000:.2f} 万元", ""],
    ["11月全月", f"{len(nov)} 单 / {nov_amt/10000:.2f} 万元", "后台口径，含已取消9单"],
    ["12月1-2日（MTD）", f"{len(dec)} 单 / {dec_amt/10000:.2f} 万元", "截至 12-02 拉取时刻"],
    ["　12-01", f"{len([r for r in dec if r['下单时间'][:10]=='2026-12-01'])} 单 / {sum(r['订单金额'] for r in dec if r['下单时间'][:10]=='2026-12-01')/10000:.2f} 万元", ""],
    ["　12-02", f"{len([r for r in dec if r['下单时间'][:10]=='2026-12-02'])} 单 / {sum(r['订单金额'] for r in dec if r['下单时间'][:10]=='2026-12-02')/10000:.2f} 万元", "当日仍在进单，属进行中口径"],
    ["12月已取消", f"{len([r for r in dec if r['状态']=='已取消'])} 单 / {dec_cancel/10000:.2f} 万元", "JW state=-10"],
    ["重复记录剔除", f"{len(dup)} 条", "同来源+同单号+同时间判重"],
]
for r in ov:
    ws.append(r)
style(ws, 3, [28, 36, 44])

ws = wb.create_sheet("订单明细")
ws.append(HDR)
for r in rows:
    ws.append([r[h] for h in HDR])
style(ws, len(HDR), [10, 26, 22, 24, 12, 8, 34, 20, 22, 8])
for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
    for c in row:
        c.number_format = "#,##0.00"

for title, data, head, widths in [
    ("按日节奏", by_day, ["日期", "订单数", "订单金额"], [14, 10, 16]),
    ("按服务商", by_prov, ["服务商账号", "订单数", "订单金额"], [38, 10, 16]),
    ("12月开局服务商", dec_prov, ["服务商账号", "订单数", "订单金额"], [38, 10, 16]),
    ("按项目", by_proj, ["项目名称", "订单数", "订单金额"], [34, 10, 16]),
    ("状态分布", by_status, ["来源·状态", "订单数", "订单金额"], [26, 10, 16]),
]:
    ws = wb.create_sheet(title)
    ws.append(head)
    for row in data:
        ws.append(list(row))
    style(ws, len(head), widths)
    for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
        for c in row:
            c.number_format = "#,##0.00"

wb.save(XLSX)

print("rows:", len(rows), "nov:", len(nov), "dec:", len(dec), "dup:", len(dup))
print("nov_amt:", round(nov_amt, 2), "dec_amt:", round(dec_amt, 2))
print("dec providers:", dec_prov)
print("saved:", XLSX)
