# -*- coding: utf-8 -*-
"""WP3 自检：BOM/表头/并集去重/无虚构/编号唯一。仅标准库。"""
import csv, os, json, collections, sys

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(V25, "04_供货能力库")
SC = os.path.join(OUT, "supply_capability.csv")
HE = os.path.join(OUT, "H_供应商及供货证据索引.csv")

# 来源并集复算
def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

g = read_csv(os.path.join(BASE, r"V2.2_真实经营诊断与增长作战战役\05_商品增长机会\G_商品增长机会池.csv"))
combo = read_csv(os.path.join(BASE, r"V2.3_真实销售执行闭环战\03_商品组合试点\C_JW商品组合行动卡.csv"))
e24 = read_csv(os.path.join(BASE, r"V2.4_首个真实客户解锁与销售验证战\04_供货核验\E_商品供货核验清单.csv"))
union = sorted({r["sku_id"].strip() for r in g} | {r["sku_id"].strip() for r in combo} | {r["商品编号"].strip() for r in e24})

checks = []
def ck(name, ok, detail=""):
    checks.append((name, ok, detail))

# BOM
for p, label in ((SC, "supply"), (HE, "H")):
    b = open(p, "rb").read(3)
    ck(f"{label} BOM(EF BB BF)", b == b"\xef\xbb\xbf", b.hex())

with open(SC, encoding="utf-8-sig", newline="") as f:
    rdr = csv.DictReader(f)
    sc_fields = rdr.fieldnames
    sc_rows = list(rdr)
with open(HE, encoding="utf-8-sig", newline="") as f:
    rdr = csv.DictReader(f)
    he_fields = rdr.fieldnames
    he_rows = list(rdr)

EXP_SC = ["SKU编号","商品名称","规格","型号","品牌","品类","计量单位","供应商编号","供应商名称",
    "供货渠道","库存状态","库存数量","库存更新时间","授权状态","授权证据","资质状态","资质证据",
    "履约状态","履约证据","交付周期","售后条件","成本来源","价格状态","价格有效期","核验状态",
    "核验人员","核验日期","风险","备注"]
EXP_HE = ["证据编号","SKU编号","证据类型","证据描述","来源系统/档案","获取时间","核验状态","风险","备注"]

ck("supply 表头 29 字段", sc_fields == EXP_SC, f"{len(sc_fields)} 字段")
ck("H 表头 9 字段", he_fields == EXP_HE, f"{len(he_fields)} 字段")
ck("supply 行数=82", len(sc_rows) == 82, str(len(sc_rows)))
ck("H 行数=82", len(he_rows) == 82, str(len(he_rows)))

sc_ids = [r["SKU编号"] for r in sc_rows]
he_ids = [r["证据编号"] for r in he_rows]
he_sku = [r["SKU编号"] for r in he_rows]
ck("supply SKU 无重复", len(set(sc_ids)) == len(sc_ids), f"{len(set(sc_ids))} unique")
ck("supply SKU 与并集一致", set(sc_ids) == set(union), f"union={len(union)}")
ck("H 证据编号无重复", len(set(he_ids)) == len(he_ids))
ck("H SKU 与主表一致", set(he_sku) == set(sc_ids))
ck("H 编号连续 EV-V25-0001..", he_ids == [f"EV-V25-{i:04d}" for i in range(1, 83)])

# 无虚构：库存数量/库存更新时间/成本来源/价格有效期必须为空；供应商编号名称必须待核验
fict = []
for r in sc_rows:
    if r["库存数量"].strip(): fict.append((r["SKU编号"], "库存数量", r["库存数量"]))
    if r["库存更新时间"].strip(): fict.append((r["SKU编号"], "库存更新时间", r["库存更新时间"]))
    if r["成本来源"].strip(): fict.append((r["SKU编号"], "成本来源", r["成本来源"]))
    if r["价格有效期"].strip(): fict.append((r["SKU编号"], "价格有效期", r["价格有效期"]))
    if not r["供应商编号"].startswith("待核验"): fict.append((r["SKU编号"], "供应商编号", r["供应商编号"]))
    if not r["供应商名称"].startswith("待核验"): fict.append((r["SKU编号"], "供应商名称", r["供应商名称"]))
ck("无虚构库存数/交期/供应商/成本/价格有效期", not fict, str(fict[:3]))

# 状态枚举合规
status_cnt = collections.Counter(r["核验状态"] for r in sc_rows)
ck("核验状态全为待核验", set(status_cnt) == {"待核验"}, dict(status_cnt))
auth = collections.Counter(r["授权状态"] for r in sc_rows)
qual = collections.Counter(r["资质状态"] for r in sc_rows)
ful = collections.Counter(r["履约状态"] for r in sc_rows)
ck("授权/资质/履约状态全待核验", set(auth) == {"待核验"} and set(qual) == {"待核验"} and set(ful) == {"待核验"})

# 证据字段不留虚构编号
ev_fict = [r["SKU编号"] for r in sc_rows if r["授权证据"].strip() and "无授权证据" not in r["授权证据"]]
ck("授权证据无虚构编号", not ev_fict)

# 价格空态复核
dim = {}
with open(os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表\dim_sku.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f): dim[r["sku_id"].strip()] = r
price_empty = all(not dim[s]["supply_price"].strip() and not dim[s]["price_ceiling"].strip() for s in union)
ck("底座价格全空（82）", price_empty)

# 状态分布（供货状态四档映射：核验状态列）
dist = {"可供货": 0, "待核验": 82, "暂不可供": 0, "已阻断": 0}

print("=== WP3 自检回执 ===")
allok = True
for name, ok, detail in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    allok &= ok
print("\n状态分布:", dist)
print("总判定:", "全部通过" if allok else "存在失败项")

sys.exit(0 if allok else 1)
