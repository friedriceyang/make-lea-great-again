# -*- coding: utf-8 -*-
"""把后台取回的 2026年11月订单数据整理成 Excel（05杨炒锅 数据台账口径）"""
import csv, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

BASE = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数"
DETAIL = os.path.join(BASE, "杨帆_2026年11月订单明细_按服务商排序.csv")
SUM = os.path.join(BASE, "汇总数据.json")
OUT = os.path.join(BASE, "杨帆_2026年11月订单汇总_杨炒锅_20261201.xlsx")

with open(SUM, encoding="utf-8") as f:
    s = json.load(f)

with open(DETAIL, encoding="utf-8-sig") as f:
    detail = list(csv.DictReader(f))

head_fill = PatternFill("solid", fgColor="1F3864")
head_font = Font(bold=True, color="FFFFFF")


def style_header(ws, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"


def autosize(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


wb = Workbook()

# 1 总览
ws = wb.active
ws.title = "总览"
sv = {x["key"]: x for x in s["bySrc"]}
jw = sv.get("JW军网", {"n": 0, "amt": 0})
jd = sv.get("JD京东", {"n": 0, "amt": 0})
cancel_amt = sum(x["amt"] for x in s["byStatus"] if x["key"] == "JW军网·已取消")
cancel_n = sum(x["n"] for x in s["byStatus"] if x["key"] == "JW军网·已取消")
done_n = sum(x["n"] for x in s["byStatus"] if x["key"].endswith("·完成") or x["key"].endswith("·已完成"))
done_amt = sum(x["amt"] for x in s["byStatus"] if x["key"].endswith("·完成") or x["key"].endswith("·已完成"))

rows_overview = [
    ["项目", "数值", "说明"],
    ["统计对象", "杨帆（salespersonId=110）", "G采通后台业务员"],
    ["统计区间", "2026-11-01 ~ 2026-11-30", "JW按 orderTime 本地时间；JD按 orderTime UTC+8 折算北京时间"],
    ["取数时间", s["generatedAt"], "本次后台实时拉取"],
    ["订单总量（全部状态）", f'{s["all"]["n"]} 单 / {s["all"]["amt"]/10000:.2f} 万元', "JW军网 + JD京东"],
    ["　其中 JW军网", f'{jw["n"]} 单 / {jw["amt"]/10000:.2f} 万元', "销售订单接口 pageList"],
    ["　其中 JD京东", f'{jd["n"]} 单 / {jd["amt"]/10000:.2f} 万元', "queryJdpOrderData 接口"],
    ["剔除已取消（JW state=-10）", f'{s["all"]["n"]-cancel_n} 单 / {(s["all"]["amt"]-cancel_amt)/10000:.2f} 万元', f'剔除 {cancel_n} 单 / {cancel_amt/10000:.2f} 万元'],
    ["已完成口径", f"{done_n} 单 / {done_amt/10000:.2f} 万元", "JW state=50 + JD state=50"],
    ["1-28日（与台账快照可比）", f'{s["to28"]["n"]} 单 / {s["to28"]["amt"]/10000:.2f} 万元', "按 下单时间<=11-28 过滤"],
    ["11-29~11-30（台账未覆盖）", f'{s["tail"]["n"]} 单 / {s["tail"]["amt"]/10000:.2f} 万元', "台账快照截至11-28"],
    ["服务商数量", f'{len(s["byProv"])} 个', "含分公司/自然人账号"],
    ["项目数", f'{len(s["byProj"])} 个', "按项目名称去重"],
]
for r in rows_overview:
    ws.append(r)
style_header(ws, 3)
autosize(ws, [30, 34, 46])

# 2 明细
ws = wb.create_sheet("订单明细")
cols = ["来源", "项目名称", "对接平台", "订单编号", "订单金额", "业务员", "服务商账号", "下单时间", "状态", "状态码"]
ws.append(cols)
for r in detail:
    ws.append([r["来源"], r["项目名称"], r["对接平台"], r["订单编号"],
               float(r["订单金额"]), r["业务员"], r["服务商账号"], r["下单时间"], r["状态"], r["状态码"]])
style_header(ws, len(cols))
autosize(ws, [10, 26, 22, 24, 12, 8, 34, 20, 22, 8])
for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
    for c in row:
        c.number_format = "#,##0.00"

# 3 按服务商
ws = wb.create_sheet("按服务商汇总")
ws.append(["序号", "服务商账号", "订单数", "订单金额(元)", "金额占比%"])
tot = s["all"]["amt"]
for i, p in enumerate(s["byProv"], start=1):
    ws.append([i, p["key"], p["n"], p["amt"], round(p["amt"] / tot * 100, 2)])
style_header(ws, 5)
autosize(ws, [6, 38, 10, 16, 12])
for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
    for c in row:
        c.number_format = "#,##0.00"

# 4 按日
ws = wb.create_sheet("按日节奏")
ws.append(["日期", "订单数", "订单金额(元)"])
for d in s["byDay"]:
    ws.append([d["date"], d["n"], d["amt"]])
style_header(ws, 3)
autosize(ws, [14, 10, 16])
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    for c in row:
        c.number_format = "#,##0.00"

# 5 按项目
ws = wb.create_sheet("按项目汇总")
ws.append(["项目名称", "订单数", "订单金额(元)"])
for p in s["byProj"]:
    ws.append([p["key"], p["n"], p["amt"]])
style_header(ws, 3)
autosize(ws, [34, 10, 16])
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    for c in row:
        c.number_format = "#,##0.00"

# 6 状态分布
ws = wb.create_sheet("状态分布")
ws.append(["来源·状态", "订单数", "订单金额(元)"])
for p in s["byStatus"]:
    ws.append([p["key"], p["n"], p["amt"]])
style_header(ws, 3)
autosize(ws, [26, 10, 16])
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    for c in row:
        c.number_format = "#,##0.00"

# 7 口径与差异说明
ws = wb.create_sheet("口径与差异")
notes = [
    ["事项", "说明", "判定"],
    ["数据来源", "G采通后台 g3-manage.tlwok.com，销售订单（JW军网）+ JD平台订单两个来源合并", "已证实（本次实测）"],
    ["日期口径", "JW orderTime 为本地时间；JD orderTime 为 UTC（+00:00），已 +8 折算北京时间后归日", "已证实（接口实测）"],
    ["11月边界", "JW 月内最早 11-02 08:24（11-01 无单）；JD 最早 11-01 15:56（北京时间）", "已证实"],
    ["JD分页", "total=4617，11月落在第1页191单+第2页164单；跨页边界 11-19 23:55Z 连续无断档", "已证实"],
    ["JD空页风险", "本次未出现空页；仍保留 pageSize=100 降级预案（昨日曾触发隔离）", "风险提示"],
    ["服务商账号", "JW取分配记录按 createTime 倒序最新一条 buyerName；JD取 serverCompanyName", "技能口径"],
    ["JW状态码", "-10=已取消、50=已完成、20=已分配（页面待收货筛选为 state=20&logisticsState=40）", "已证实（抓包核对）"],
    ["JD状态码", "10=待分配、20=等待出库、30=等待发货、40=等待确认收货、50=完成（按总量比对确认）", "已证实（总量比对）"],
    ["与台账差异", "台账11月：540笔/322.09万（业务日期口径，含EAS 86笔、妥了网8笔、G采通委托446笔）", "口径不同，不可直接相减"],
    ["可比区间", "后台下单时间1-28日：479单/312.58万；台账G采通委托446单/300.69万，差33单/11.89万", "待核实（归月口径/快照时点差异）"],
    ["11-29/30补口", "后台新增 40单/5.99万，台账快照未覆盖", "待入账"],
    ["只读声明", "全程只读查询，未在后台做确认/分配/售后/取消等任何写操作", "已遵守"],
]
for r in notes:
    ws.append(r)
style_header(ws, 3)
autosize(ws, [18, 78, 30])

wb.save(OUT)
print("saved:", OUT)
print("detail rows:", len(detail))
