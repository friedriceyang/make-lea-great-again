# -*- coding: utf-8 -*-
import openpyxl, io, sys, json, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
P = r"D:\WXWork\1688857833560494\Cache\File\2026-11\杨帆客户_FY26交易数据_剔平台链融_按2.0表_更新至20261130.xlsx"
wb = openpyxl.load_workbook(P, read_only=True, data_only=True)

print("=== 分产品汇总 ===")
ws = wb['分产品汇总']
for r in ws.iter_rows(min_row=6, values_only=True):
    if r[0] is not None:
        print("  ", [str(c)[:20] if c is not None else "" for c in r])

print("\n=== 交易汇总(前25行) ===")
ws2 = wb['交易汇总']
for i, r in enumerate(ws2.iter_rows(min_row=6, values_only=True)):
    if r[0] is None: continue
    print("  ", [str(c)[:16] if c is not None else "" for c in r])
    if i > 26: break
wb.close()
