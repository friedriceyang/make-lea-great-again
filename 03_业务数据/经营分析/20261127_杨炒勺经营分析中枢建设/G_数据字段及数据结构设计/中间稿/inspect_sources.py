# -*- coding: utf-8 -*-
# 只读巡检既有台账结构（不改任何源文件）
import csv, os, openpyxl

BASE = r"D:\makeleagreatagain\03_业务数据"
xlsx_master = os.path.join(BASE, r"数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx")
xlsx_t01 = os.path.join(BASE, r"商机档案\商机台账_广东_20261127.xlsx")
csv_dir = os.path.join(BASE, r"数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案")

def dump_xlsx(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    print("=" * 80)
    print("XLSX:", path)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        print("-" * 60)
        print("SHEET:", ws.title, "| rows:", len(rows))
        if rows:
            print("HEADERS:", rows[0])
            for r in rows[1:3]:
                print("ROW:", r)

def dump_csv(path):
    print("=" * 80)
    print("CSV:", path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = list(csv.reader(f))
    print("rows:", len(rd), "| headers:", rd[0] if rd else None)
    for r in rd[1:3]:
        print("ROW:", r)

dump_xlsx(xlsx_master)
dump_xlsx(xlsx_t01)
for fn in ["客户档案.csv", "历史采购明细表.csv", "跟进任务台账.csv"]:
    dump_csv(os.path.join(csv_dir, fn))
