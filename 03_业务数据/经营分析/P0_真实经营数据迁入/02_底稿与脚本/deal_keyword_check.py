# -*- coding: utf-8 -*-
"""提取成交类关键词上下文，供疑似成交裁决复核。"""
import os, csv, json, re
import openpyxl

BASE = r"D:\makeleagreatagain\03_业务数据"
DIRS = [
    r"D:\makeleagreatagain\03_业务数据\商机档案\20261127_杨炒面实战测试",
    r"D:\makeleagreatagain\03_业务数据\客户研究\20261127_杨炒粉实战",
    r"D:\makeleagreatagain\03_业务数据\销售策略\20261127_杨炒饼实战",
    r"D:\makeleagreatagain\03_业务数据\供货核验\20261127_杨炒蛋实战",
    r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战",
    r"D:\makeleagreatagain\03_业务数据\指挥决策\20261127_杨炒饭首轮指挥实战",
    r"D:\makeleagreatagain\03_业务数据\执行追踪\20261127_炒炒军团48小时执行战",
    r"D:\makeleagreatagain\03_业务数据\业务突破\20261127_炒炒军团第三轮业务突破战",
]
EXTRA = [
    r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx",
    r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx",
]
KW = ["成交金额", "成交价", "成交额", "中标金额", "中标价", "中标记录", "成交客户", "成交订单", "成交商品",
      "我方中标", "回款", "合同额", "合同金额", "签约金额", "已签约", "已成交", "订单号", "合同编号"]
ORDER_PAT = re.compile(r"\b(JDJY|JD|JW)\s*[-]?\d{6,}")

def lines_of(path):
    ext = os.path.splitext(path)[1].lower()
    out = []
    try:
        if ext == ".xlsx":
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    out.append(" | ".join("" if c is None else str(c) for c in row))
            wb.close()
        elif ext == ".csv":
            with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
                for r in csv.reader(f):
                    out.append(" | ".join(r))
        elif ext in (".md", ".py", ".json", ".txt", ".bak"):
            with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
                out = f.read().splitlines()
    except Exception as e:
        out.append(f"__ERR__ {e!r}")
    return out

files = []
for d in DIRS:
    for dp, _, fs in os.walk(d):
        for fn in fs:
            files.append(os.path.join(dp, fn))
files += EXTRA

for p in files:
    lines = lines_of(p)
    hits = []
    for i, ln in enumerate(lines):
        for k in KW:
            if k in ln:
                hits.append((k, ln.strip()[:160]))
                break
        if ORDER_PAT.search(ln):
            hits.append(("订单号模式", ORDER_PAT.search(ln).group(0) + " :: " + ln.strip()[:120]))
    if hits:
        print("=" * 100)
        print(p)
        for k, t in hits[:12]:
            print(f"  [{k}] {t}")
