# -*- coding: utf-8 -*-
"""只读核验既有台账：字段、取值分布、品类枚举。不修改任何既有文件。"""
import openpyxl, csv, io, sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

base = r"D:\makeleagreatagain\03_业务数据"
main_xlsx = base + r"\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
t01_xlsx = base + r"\商机档案\商机台账_广东_20261127.xlsx"
sku_csv = base + r"\供货核验\20261127_杨炒蛋实战\D_SKU候选明细_终版.csv"

def dump_xlsx(path, tag):
    wb = openpyxl.load_workbook(path, data_only=True)
    print("="*80)
    print(tag, "sheets:", wb.sheetnames)
    for sn in wb.sheetnames:
        ws = wb[sn]
        print("-"*60)
        print(f"[{sn}] rows={ws.max_row} cols={ws.max_column}")
        rows = list(ws.iter_rows(values_only=True))
        if not rows: continue
        hdr = [str(c) if c is not None else "" for c in rows[0]]
        print("HEADER:", hdr)
        # 只对商机主台账/商机台账做取值分布
        if sn in ("商机主台账", "商机台账"):
            data = [r for r in rows[1:] if any(c is not None and str(c).strip() for c in r)]
            print("data rows:", len(data))
            for idx, h in enumerate(hdr):
                vals = [str(r[idx]).strip() if idx < len(r) and r[idx] is not None else "" for r in data]
                nonempty = [v for v in vals if v]
                if h in ("商机等级", "商机状态", "响应期状态", "商机等级 ", "当前负责人", "下一步行动", "采购品类", "区域", "渠道", "来源渠道", "purchase_method", "预算口径"):
                    print(f"  分布[{h}]:", Counter(nonempty).most_common())
            # 组合分布：等级+状态
            gi = next((i for i,h in enumerate(hdr) if h=="商机等级"), None)
            si = next((i for i,h in enumerate(hdr) if h=="商机状态"), None)
            ri = next((i for i,h in enumerate(hdr) if h=="响应期状态"), None)
            if gi is not None and si is not None:
                combo = Counter((str(r[gi]).strip(), str(r[si]).strip()) for r in data)
                print("  组合(等级,状态):", combo.most_common())
            if ri is not None:
                print("  响应期状态分布:", Counter(str(r[ri]).strip() for r in data).most_common())
            # 品类枚举
            ci = next((i for i,h in enumerate(hdr) if "品类" in h), None)
            if ci is not None:
                print("  品类原文枚举:", Counter(str(r[ci]).strip() for r in data if r[ci]).most_common())

dump_xlsx(main_xlsx, "主台账汇总")
dump_xlsx(t01_xlsx, "T01 商机台账广东")

print("="*80)
print("SKU 候选明细 CSV:")
with io.open(sku_csv, encoding="utf-8-sig", newline="") as f:
    rd = csv.reader(f)
    rows = list(rd)
print("rows:", len(rows), "cols:", len(rows[0]) if rows else 0)
print("HEADER:", rows[0] if rows else [])
for r in rows[1:4]:
    print("示例:", r)
