# -*- coding: utf-8 -*-
"""交付物自检：禁用词、KPI 编号合法性、CSV 结构/编码、行数统计。只读。"""
import os, re, csv, io, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
DIRS = ["D_销售漏斗分析体系", "F_商品及品类分析体系"]
FORBID = ["TBD", "待补充", "XXX占位", "待填写", "此处省略"]
KPI_RE = re.compile(r"KPI-(PERF|CUST|ORD|SKU|FUNNEL|GROW|ALERT)-(\d{2})")
VALID = {f"KPI-{d}-{n:02d}" for d, n in [
    ("PERF", i) for i in range(1, 13)] + [("CUST", i) for i in range(1, 13)] +
    [("ORD", i) for i in range(1, 11)] + [("SKU", i) for i in range(1, 12)] +
    [("FUNNEL", i) for i in range(1, 12)] + [("GROW", i) for i in range(1, 13)] +
    [("ALERT", i) for i in range(1, 11)]}

for d in DIRS:
    base = os.path.join(ROOT, d)
    print("=" * 70)
    print(d)
    for fn in sorted(os.listdir(base)):
        p = os.path.join(base, fn)
        if not os.path.isfile(p):
            continue
        raw = open(p, "rb").read()
        enc_ok = raw[:3] == b"\xef\xbb\xbf" if fn.endswith(".csv") else True
        txt = raw.decode("utf-8-sig")
        forbid = [w for w in FORBID if w in txt]
        ids = {f"KPI-{m.group(1)}-{m.group(2)}" for m in KPI_RE.finditer(txt)}
        bad = sorted(i for i in ids if i not in VALID)
        decl = ("00_口径基线" in txt) or ("口径基线_作业规范" in txt)
        extra = []
        if fn.endswith(".csv"):
            with io.open(p, encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            extra.append(f"csv rows={len(rows)} cols={len(rows[0])}")
        else:
            extra.append(f"lines={txt.count(chr(10))+1}")
        print(f"  {fn} | BOM={enc_ok} | 禁用词={forbid or '无'} | 字典外KPI={bad or '无'} | 口径声明={decl} | {'; '.join(extra)}")
        if ids:
            print(f"    引用KPI: {sorted(ids)}")

# 统计品类树与指标清单行数
print("=" * 70)
for fn in ["F_品类树与分类规则_20261127.csv", "F_SKU分析指标清单_20261127.csv",
           "D_漏斗阶段定义与字段映射_20261127.csv", "D_商机阶段初始化映射_20261127.csv"]:
    for d in DIRS:
        p = os.path.join(ROOT, d, fn)
        if os.path.exists(p):
            with io.open(p, encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            print(fn, "数据行=", len(rows) - 1)
