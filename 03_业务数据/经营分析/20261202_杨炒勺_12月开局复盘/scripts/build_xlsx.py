# -*- coding: utf-8 -*-
"""生成 复盘数据包.xlsx：总览/11月渠道状态/客户TOP/项目TOP/12月开局/12月逐单/口径情景。"""
import csv, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = json.load(open(os.path.join(BASE, "baseline_recompute.json"), encoding="utf-8"))
SRC = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"

wb = Workbook()
hdr_fill = PatternFill("solid", fgColor="D9E1F2")
hdr_font = Font(bold=True)

def style_header(ws, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = hdr_fill; cell.font = hdr_font

# 1 总览
ws = wb.active; ws.title = "总览"
ws.append(["指标", "单量", "金额(元)", "金额(万)", "占比%", "证据/口径"])
nov = r["nov"]; dec = r["dec"]
rows = [
    ["全量 11-01~12-02", r["total"]["n"], r["total"]["amt"], round(r["total"]["amt"]/10000, 2), 100.00, "【事实】CSV 539 行求和"],
    ["11月全月（后台下单时间口径）", nov["n"], nov["amt"], round(nov["amt"]/10000, 2), 100.00, "【事实】保留口径，未剔取消"],
    ["12月开局 12-01~02", dec["n"], dec["amt"], round(dec["amt"]/10000, 2), 100.00, "【事实】12-02 进行中·非终值"],
    ["12-01（终值）", r["dec_daily"]["2026-12-01"]["n"], r["dec_daily"]["2026-12-01"]["amt"], round(r["dec_daily"]["2026-12-01"]["amt"]/10000, 2), round(r["dec_daily"]["2026-12-01"]["amt"]/dec["amt"]*100, 2), "【事实】"],
    ["12-02（进行中·非终值）", r["dec_daily"]["2026-12-02"]["n"], r["dec_daily"]["2026-12-02"]["amt"], round(r["dec_daily"]["2026-12-02"]["amt"]/10000, 2), round(r["dec_daily"]["2026-12-02"]["amt"]/dec["amt"]*100, 2), "【事实】进行中快照"],
    ["11月同期 11-01~02", r["nov_early_1_2"]["n"], r["nov_early_1_2"]["amt"], round(r["nov_early_1_2"]["amt"]/10000, 2), round(r["nov_early_1_2"]["amt"]/nov["amt"]*100, 2), "【事实】节奏对比基数"],
]
for x in rows: ws.append(x)
style_header(ws, 6)

# 2 11月渠道+状态
ws = wb.create_sheet("11月渠道状态")
ws.append(["类别", "分组", "单量", "金额(元)", "金额(万)", "金额占比%", "笔均(元)"])
for k, v in r["nov_by_source"].items():
    ws.append(["渠道", k, v["n"], v["amt"], round(v["amt"]/10000, 2), round(v["amt"]/nov["amt"]*100, 2), v["avg"]])
for k, v in r["nov_by_status"].items():
    ws.append(["状态", k, v["n"], v["amt"], round(v["amt"]/10000, 2), round(v["amt"]/nov["amt"]*100, 2), v["avg"]])
ws.append(["口径", "剔除已取消", r["nov_excl_cancelled"]["n"], r["nov_excl_cancelled"]["amt"], round(r["nov_excl_cancelled"]["amt"]/10000, 2), round(r["nov_excl_cancelled"]["amt"]/nov["amt"]*100, 2), round(r["nov_excl_cancelled"]["amt"]/r["nov_excl_cancelled"]["n"], 2)])
style_header(ws, 7)

# 3 客户TOP
ws = wb.create_sheet("11月客户TOP10")
ws.append(["排名", "服务商账号", "单量", "金额(元)", "金额(万)", "占比%", "笔均(元)", "备注"])
for i, (k, v) in enumerate(list(r["nov_customers"].items())[:10], 1):
    note = "正常采购·计入业绩（用户2026-12-02裁定）" if k == "宁波臻庆信息技术有限公司" else "【事实】"
    ws.append([i, k, v["n"], v["amt"], round(v["amt"]/10000, 2), v["share"], v["avg"], note])
ws.append([])
ws.append(["CR1", r["nov_cr1"], "CR3", r["nov_cr3"], "CR5", r["nov_cr5"], "CR10", r["nov_cr10"]])
style_header(ws, 8)

# 4 项目TOP
ws = wb.create_sheet("11月项目TOP10")
ws.append(["排名", "项目名称", "单量", "金额(元)", "金额(万)", "占比%", "笔均(元)"])
for i, (k, v) in enumerate(list(r["nov_projects"].items())[:10], 1):
    ws.append([i, k, v["n"], v["amt"], round(v["amt"]/10000, 2), v["share"], round(v["amt"]/v["n"], 2)])
ws.append(["—", "3C 相关项目合计", r["nov_3c"]["n"], r["nov_3c"]["amt"], round(r["nov_3c"]["amt"]/10000, 2), r["nov_3c"]["share"], round(r["nov_3c"]["amt"]/r["nov_3c"]["n"], 2)])
style_header(ws, 7)

# 5 12月开局服务商
ws = wb.create_sheet("12月开局服务商")
ws.append(["排名", "服务商账号", "单量", "金额(元)", "金额(万)", "占比%", "笔均(元)"])
for i, (k, v) in enumerate(r["dec_customers"].items(), 1):
    ws.append([i, k, v["n"], v["amt"], round(v["amt"]/10000, 2), v["share"], v["avg"]])
style_header(ws, 7)

# 6 12月逐单
ws = wb.create_sheet("12月逐单")
ws.append(["下单时间", "渠道", "订单编号", "金额(元)", "服务商账号", "状态", "项目名称"])
for o in r["dec_orders"]:
    ws.append([o["time"], o["source"], o["id"], o["amt"], o["cust"], o["status"], o["proj"]])
style_header(ws, 7)

# 7 口径情景
ws = wb.create_sheet("口径情景")
ws.append(["口径", "单量", "金额(元)", "金额(万)", "说明", "证据"])
ws.append(["保留口径（7组同单号多行全保留）", nov["n"], nov["amt"], round(nov["amt"]/10000, 2), "基准口径", "【事实】"])
ws.append(["按订单编号强去重（每组留1行）", r["nov_dedup_orderid"]["n"], r["nov_dedup_orderid"]["amt"], round(r["nov_dedup_orderid"]["amt"]/10000, 2), "敏感性情景：与保留口径差 7 单 / 11.73 万", "【事实】（情景测算）"])
ws.append(["本地台账口径（业务日期，含EAS/妥了网）", 540, 3220900.00, 322.09, "台账 540 笔/322.09 万；与后台数字并列留存", "【事实】（台账快照）"])
style_header(ws, 6)

for ws in wb.worksheets:
    for col in ws.columns:
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(w + 2, 48)

out = os.path.join(BASE, "复盘数据包.xlsx")
wb.save(out)
print("xlsx 已保存:", out)
