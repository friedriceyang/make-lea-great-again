# -*- coding: utf-8 -*-
"""只读核验：SKU CSV 全量字段分布 + 历史采购明细品类/口径分布。"""
import csv, io, sys, openpyxl
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

base = r"D:\makeleagreatagain\03_业务数据"
sku_csv = base + r"\供货核验\20261127_杨炒蛋实战\D_SKU候选明细_终版.csv"
hist_csv = base + r"\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\历史采购明细表.csv"
t01 = base + r"\商机档案\商机台账_广东_20261127.xlsx"

with io.open(sku_csv, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
hdr = rows[0]
print("SKU CSV cols:", hdr)
data = [r for r in rows[1:] if any(c.strip() for c in r)]
print("SKU rows:", len(data))
for i, h in enumerate(hdr):
    vals = [r[i].strip() for r in data if i < len(r) and r[i].strip()]
    print(f"  [{h}] 非空 {len(vals)}; 样例:", vals[:4])

print("="*70)
wb = openpyxl.load_workbook(t01, data_only=True)
ws = wb["商机台账"]
rows = list(ws.iter_rows(values_only=True))
h = [str(c) if c else "" for c in rows[0]]
di = [r for r in rows[1:] if any(c is not None and str(c).strip() for c in r)]
gi = h.index("商机等级"); si = h.index("响应期状态"); ci = h.index("采购品类")
print("T01 等级×响应期:")
combo = Counter((str(r[gi]).strip(), str(r[si]).strip()) for r in di)
for k, v in combo.most_common():
    print(" ", v, k)

print("="*70)
with io.open(hist_csv, encoding="utf-8-sig", newline="") as f:
    hrows = list(csv.reader(f))
print("历史采购明细 rows:", len(hrows)-1, "hdr:", hrows[0])
hi_cat = hrows[0].index("采购品类"); hi_kind = hrows[0].index("金额口径（预算/成交/框架单价/下浮率分列）")
print("品类:", Counter(r[hi_cat].strip() for r in hrows[1:] if r[hi_cat]).most_common())
print("口径:", Counter(r[hi_kind].strip() for r in hrows[1:] if r[hi_kind]).most_common())
