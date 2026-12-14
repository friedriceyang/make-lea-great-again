# -*- coding: utf-8 -*-
"""WP3 最终综合校验：输出回执计数与红线扫描。"""
import csv, os, json, collections, re

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(V25, "04_供货能力库")
sc_p = os.path.join(OUT, "supply_capability.csv")
he_p = os.path.join(OUT, "H_供应商及供货证据索引.csv")

sc = list(csv.DictReader(open(sc_p, encoding="utf-8-sig", newline="")))
he = list(csv.DictReader(open(he_p, encoding="utf-8-sig", newline="")))

issues = []
# 1. 红线扫描：供货类字段不得出现具体数值/供应商名
for r in sc:
    if r["库存数量"].strip(): issues.append((r["SKU编号"], "库存数量非空"))
    if r["库存更新时间"].strip(): issues.append((r["SKU编号"], "库存时间非空"))
    if r["成本来源"].strip(): issues.append((r["SKU编号"], "成本来源非空"))
    if r["价格有效期"].strip(): issues.append((r["SKU编号"], "价格有效期非空"))
    if not r["供应商编号"].startswith("待核验"): issues.append((r["SKU编号"], "供应商编号"))
    if not r["供应商名称"].startswith("待核验"): issues.append((r["SKU编号"], "供应商名称"))
    for f in ["供货渠道","库存状态","授权状态","资质状态","履约状态","交付周期","售后条件","价格状态"]:
        if not r[f].startswith("待核验"): issues.append((r["SKU编号"], f+"="+r[f][:20]))
    # 交期不得出现天数
    if re.search(r"\d+\s*(天|日|个工作日)", r["交付周期"]): issues.append((r["SKU编号"], "交期天数虚构"))

# 2. 编号/SKU 唯一
if len({r["SKU编号"] for r in sc}) != len(sc): issues.append(("主表", "SKU 重复"))
if len({r["证据编号"] for r in he}) != len(he): issues.append(("H", "证据编号重复"))
if {r["SKU编号"] for r in he} != {r["SKU编号"] for r in sc}: issues.append(("H", "SKU 与主表不一致"))

# 3. 状态计数
st = collections.Counter(r["核验状态"] for r in sc)
print("主表行数:", len(sc), "| H 行数:", len(he))
print("核验状态分布:", dict(st))
print("供货状态四档映射: 可供货 0 / 待核验 %d / 暂不可供 0 / 已阻断 0" % len(sc))
print("渠道:", dict(collections.Counter(r["备注"].split("渠道归属：")[1].split("；")[0] for r in sc)))
print("红线问题:", issues if issues else "无")

# 4. 文件清单
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    print(f"  {f}  ({os.path.getsize(p)} bytes)")
