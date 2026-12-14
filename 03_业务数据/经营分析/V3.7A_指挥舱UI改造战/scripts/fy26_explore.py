# -*- coding: utf-8 -*-
import openpyxl, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
P = r"D:\WXWork\1688857833560494\Cache\File\2026-11\杨帆客户_FY26交易数据_剔平台链融_按2.0表_更新至20261130.xlsx"
wb = openpyxl.load_workbook(P, read_only=True, data_only=True)
print("sheets:", wb.sheetnames)
for sn in wb.sheetnames:
    ws = wb[sn]
    print("\n=== sheet:", sn, "dims:", ws.max_row, "x", ws.max_column, "===")
    rows = list(ws.iter_rows(min_row=1, max_row=6, values_only=True))
    for i, r in enumerate(rows):
        print(f"  R{i+1}:", [str(c)[:18] if c is not None else "" for c in r])
wb.close()
