# -*- coding: utf-8 -*-
import csv, os, re, openpyxl
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
G = os.path.join(ROOT, "G_数据字段及数据结构设计")
H = os.path.join(ROOT, "H_数据质量检查标准")

def show(p):
    for dirpath, _, files in os.walk(p):
        for fn in files:
            fp = os.path.join(dirpath, fn)
            print(os.path.relpath(fp, ROOT), os.path.getsize(fp))

print("== G =="); show(G)
print("== H =="); show(H)

# 规则清单
with open(os.path.join(H, "H_质检规则清单_20261127.csv"), encoding="utf-8-sig") as f:
    rules = list(csv.DictReader(f))
print("规则数:", len(rules), "| 列:", list(rules[0].keys()))

# 结果清单
with open(os.path.join(H, "H_质检结果_示例_20261127.csv"), encoding="utf-8-sig") as f:
    res = list(csv.DictReader(f))
print("结果行数:", len(res), "| 列:", list(res[0].keys()))

# 字典 xlsx
wb = openpyxl.load_workbook(os.path.join(G, "G_字段级数据字典_20261127.xlsx"))
print("字典 sheets:", wb.sheetnames)
tot = 0
for ws in wb.worksheets:
    tot += ws.max_row - 1
print("字典字段行数:", tot)

# 关联索引 / 枚举
with open(os.path.join(G, "G_表关联索引_20261127.csv"), encoding="utf-8-sig") as f:
    rel = list(csv.reader(f))
print("关联索引:", len(rel)-1, "行, 列:", rel[0])
with open(os.path.join(G, "G_字段命名与枚举规范_20261127.csv"), encoding="utf-8-sig") as f:
    en = list(csv.reader(f))
print("枚举:", len(en)-1, "行, 列:", en[0])

# 禁用占位词扫描（成品 md/csv/xlsx 文本）
banned = ["TBD", "待补充", "XXX占位", "xxx占位"]
def scan_text(t, where):
    for b in banned:
        if b in t:
            print("命中禁用词:", b, where)

for p in [G, H]:
    for dirpath, _, files in os.walk(p):
        if "中间稿" in dirpath:
            continue
        for fn in files:
            fp = os.path.join(dirpath, fn)
            if fn.endswith(".md") or fn.endswith(".csv"):
                scan_text(open(fp, encoding="utf-8-sig").read(), fp)
            elif fn.endswith(".xlsx"):
                w = openpyxl.load_workbook(fp)
                for ws in w.worksheets:
                    for row in ws.iter_rows(values_only=True):
                        for v in row:
                            if v: scan_text(str(v), fp)
print("占位词扫描完成")
