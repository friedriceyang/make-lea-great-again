# -*- coding: utf-8 -*-
"""04 探查桌面 46MB 报备明细表：sheet 名、表头、是否含客户经理/杨帆名单。"""
import sys, io
import openpyxl
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
p = r"C:\Users\LEA\Desktop\21年4月-26年9月京东报备明细表-v3.0版.xlsx"
wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
print("sheets:", wb.sheetnames)
for sh in wb.sheetnames:
    ws = wb[sh]
    print(sh, "max_row=", ws.max_row, "max_col=", ws.max_column)
    rows = ws.iter_rows(min_row=1, max_row=4, values_only=True)
    for r in rows:
        print("  ", r[:12])
wb.close()
