# -*- coding: utf-8 -*-
"""生成 2026年12月1-7日 杨帆 京东/军网订单汇总 xlsx"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(os.path.join(BASE, 'dec_rows_20261207.json'), encoding='utf-8'))
agg = json.load(open(os.path.join(BASE, '汇总_20261207.json'), encoding='utf-8'))

wb = Workbook()
hdr_font = Font(bold=True, color='FFFFFF')
hdr_fill = PatternFill('solid', fgColor='1F4E79')
thin = Side(style='thin', color='BFBFBF')
border = Border(left=thin, right=thin, top=thin, bottom=thin)


def style_header(ws, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
    ws.freeze_panes = 'A2'


def autofit(ws):
    for col in ws.columns:
        w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(10, w * 1.9), 42)


# 1 总览
ws = wb.active
ws.title = '总览'
total_n = agg['total']['单数']
total_amt = agg['total']['金额']
cancel = [r for r in rows if r['状态'] == '已取消']
cancel_amt = round(sum(r['订单金额'] for r in cancel), 2)
data = [
    ['统计区间', '2026-12-01 至 2026-12-07（截止取数时点）'],
    ['业务员', '杨帆（salespersonId=110）'],
    ['数据来源', 'G采通后台 g3-manage.tlwok.com：JW军网销售订单 + JD京东平台订单'],
    ['订单总数（含取消）', total_n],
    ['订单金额合计（含取消）', total_amt],
    ['其中：已取消', f'{len(cancel)} 单 / {cancel_amt:.2f}'],
    ['有效单数（剔除取消）', total_n - len(cancel)],
    ['有效金额（剔除取消）', round(total_amt - cancel_amt, 2)],
    ['JW军网', f"{[x for x in agg['bySrc'] if x['来源']=='JW军网'][0]['单数']} 单 / {[x for x in agg['bySrc'] if x['来源']=='JW军网'][0]['金额']:.2f}"],
    ['JD京东', f"{[x for x in agg['bySrc'] if x['来源']=='JD京东'][0]['单数']} 单 / {[x for x in agg['bySrc'] if x['来源']=='JD京东'][0]['金额']:.2f}"],
    ['单均金额', round(total_amt / total_n, 2)],
    ['最大单笔', f"202609110139-4 / 74810.00 / 2026-12-07 / 企采-线下投标"],
]
ws.append(['项目', '数值'])
for d in data:
    ws.append(d)
style_header(ws, 2)
for attr in agg['byDay']:
    pass
autofit(ws)

# 2 明细
ws = wb.create_sheet('明细')
cols = ['来源', '项目名称', '对接平台', '订单编号', '订单金额', '业务员', '服务商账号', '下单时间', '状态']
ws.append(cols)
for r in sorted(rows, key=lambda x: x['下单时间'], reverse=True):
    ws.append([r['来源'], r['项目名称'], r['对接平台'], r['订单编号'], r['订单金额'], r['业务员'], r['服务商账号'], r['下单时间'], r['状态']])
style_header(ws, len(cols))
for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
    row[0].number_format = '#,##0.00'
autofit(ws)

# 3 按日
ws = wb.create_sheet('按日')
ws.append(['日期', '单数', '金额', 'JW军网单数', 'JD京东单数'])
for d in agg['byDay']:
    ws.append([d['日期'], d['单数'], d['金额'], d['JW'], d['JD']])
ws.append(['合计', total_n, total_amt, '', ''])
style_header(ws, 5)
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    row[0].number_format = '#,##0.00'
autofit(ws)

# 4 按服务商
ws = wb.create_sheet('按服务商')
ws.append(['服务商账号', '单数', '金额', '金额占比'])
for p in agg['byProv']:
    ws.append([p['服务商账号'], p['单数'], p['金额'], round(p['金额'] / total_amt * 100, 2)])
style_header(ws, 4)
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    row[0].number_format = '#,##0.00'
for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
    row[0].number_format = '0.00"%"'
autofit(ws)

# 5 按项目
ws = wb.create_sheet('按项目')
ws.append(['项目名称', '单数', '金额', '金额占比'])
for p in agg['byProj']:
    ws.append([p['项目名称'], p['单数'], p['金额'], round(p['金额'] / total_amt * 100, 2)])
style_header(ws, 4)
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
    row[0].number_format = '#,##0.00'
autofit(ws)

# 6 按状态
ws = wb.create_sheet('按状态')
ws.append(['来源', '状态', '单数', '金额'])
for s in agg['byStatus']:
    ws.append([s['来源'], s['状态'], s['单数'], s['金额']])
style_header(ws, 4)
for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
    row[0].number_format = '#,##0.00'
autofit(ws)

# 7 大额TOP10
ws = wb.create_sheet('大额TOP10')
ws.append(['排名', '来源', '订单编号', '金额', '下单时间', '服务商账号', '状态', '项目名称'])
big = sorted(rows, key=lambda x: -x['订单金额'])[:10]
for i, r in enumerate(big, 1):
    ws.append([i, r['来源'], r['订单编号'], r['订单金额'], r['下单时间'], r['服务商账号'], r['状态'], r['项目名称']])
style_header(ws, 8)
for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
    row[0].number_format = '#,##0.00'
autofit(ws)

out = os.path.join(BASE, '杨帆_本月订单_20261201-20261207_汇总.xlsx')
wb.save(out)
print('saved', out)
print('rows', len(rows), 'amt', total_amt)
