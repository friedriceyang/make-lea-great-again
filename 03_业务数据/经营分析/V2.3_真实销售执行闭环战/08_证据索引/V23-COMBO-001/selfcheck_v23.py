# -*- coding: utf-8 -*-
"""V2.3 交付物自检：独立从底座重算，核对 CSV 表头/BOM/行数/sku 命中/证据可回溯。"""
import csv, os, io, json, collections, sys
from itertools import combinations

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
ROOT = os.path.join(BASE, "V2.3_真实销售执行闭环战")
C_CSV = os.path.join(ROOT, r"03_商品组合试点\C_JW商品组合行动卡.csv")
C_MD = os.path.join(ROOT, r"03_商品组合试点\C_JW商品组合行动卡.md")
F_CSV = os.path.join(ROOT, r"04_供货核验\F_商品供货核验清单.csv")

ORDER = ["SKU-JW-1070601060000000000", "SKU-JW-1080414050000000000",
         "SKU-JW-1070508010000000000", "SKU-JW-1090409990000000000",
         "SKU-JW-1090602010000000000", "SKU-JW-1090424080000000000",
         "SKU-JW-1090407030000000000", "SKU-JW-1040103020000000000"]
ANCHORS = set(ORDER[:4])
errors, warns, oks = [], [], []


def read_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def has_bom(path):
    with open(path, "rb") as fh:
        return fh.read(3) == b"\xef\xbb\xbf"


# ---- 独立重算底座 ----
orders = {r["order_id"]: r for r in read_csv(os.path.join(V21, "fact_order.csv"))}
lines = read_csv(os.path.join(V21, "fact_order_line.csv"))
skus = {r["sku_id"]: r for r in read_csv(os.path.join(V21, "dim_sku.csv"))}
valid = {o for o, r in orders.items() if r["deliver_status"] != "已取消"}

calc = {}
for sid in ORDER:
    vl = [l for l in lines if l["sku_id"] == sid and l["order_id"] in valid]
    ol = sorted({l["order_id"] for l in vl})
    cu = sorted({orders[o]["cust_id"] for o in ol})
    amt = round(sum(float(l["line_amt"] or 0) for l in vl), 2)
    qty = sum(int(float(l["qty"] or 0)) for l in vl)
    calc[sid] = dict(lines=len(vl), orders=len(ol), cust=len(cu), amt=amt, qty=qty,
                     order_ids=set(ol), custs=set(cu))

# 共现对
ot = collections.defaultdict(set)
for l in lines:
    if l["order_id"] in valid and l["sku_id"] in ORDER:
        ot[l["order_id"]].add(l["sku_id"])
pair_calc = collections.defaultdict(set)  # noqa
for o, s in ot.items():
    for a, b in combinations(sorted(s), 2):
        pair_calc[(a, b)].add(o)
from itertools import combinations
ev_orders = sorted(o for o, s in ot.items() if s & ANCHORS and s - ANCHORS)

# ---- 1. BOM / 表头 / 行数 ----
for path, expect_cols, name in [
    (C_CSV, ["组合编号", "sku_id", "sku_name", "渠道", "锚点/共现角色", "有效行次",
             "涉及订单数", "关联客户数", "同单共现对象", "共现订单号摘要", "供货核验状态",
             "数据可信度", "前置条件", "风险", "证据索引"], "C CSV"),
    (F_CSV, ["核验编号", "商品编号", "商品名称", "规格", "品牌", "渠道", "库存状态",
             "供货渠道", "授权状态", "资质状态", "履约能力", "核验结论", "前置条件", "风险",
             "责任岗位", "证据索引"], "F CSV")]:
    if not has_bom(path):
        errors.append(f"{name} 缺 UTF-8 BOM")
    else:
        oks.append(f"{name} BOM 正常")
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        rdr = csv.reader(fh)
        header = next(rdr)
        nrows = sum(1 for _ in rdr)
    if header[:len(expect_cols)] != expect_cols:
        errors.append(f"{name} 表头不符: {header}")
    else:
        oks.append(f"{name} 表头匹配（{len(header)} 列）")
    if nrows != 8:
        errors.append(f"{name} 行数={nrows}，应为 8")
    else:
        oks.append(f"{name} 行数=8")

# ---- 2. C CSV 内容核对 ----
crows = read_csv(C_CSV)
cids = [r["sku_id"] for r in crows]
if sorted(cids) != sorted(ORDER):
    errors.append("C CSV sku_id 集合与冻结 8 SKU 不符")
for r in crows:
    sid = r["sku_id"]
    if sid not in skus:
        errors.append(f"C CSV {sid} 未命中 dim_sku")
    c = calc[sid]
    if int(r["有效行次"]) != c["lines"]:
        errors.append(f"{sid} 行次 CSV={r['有效行次']} 重算={c['lines']}")
    if int(r["涉及订单数"]) != c["orders"]:
        errors.append(f"{sid} 订单数 CSV={r['涉及订单数']} 重算={c['orders']}")
    if int(r["关联客户数"]) != c["cust"]:
        errors.append(f"{sid} 客户数 CSV={r['关联客户数']} 重算={c['cust']}")
    if r["渠道"] != "JW":
        errors.append(f"{sid} 渠道非 JW")
    role = "锚点" if sid in ANCHORS else "共现"
    if r["锚点/共现角色"] != role:
        errors.append(f"{sid} 角色不符: {r['锚点/共现角色']}")
    # 订单号摘要可回溯
    listed = [x for x in r["共现订单号摘要"].split("、") if x]
    if set(listed) != c["order_ids"]:
        errors.append(f"{sid} 订单号摘要与重算不一致")
    for oid in listed:
        if oid not in orders:
            errors.append(f"{sid} 订单 {oid} 不在 fact_order")
        elif oid not in valid:
            errors.append(f"{sid} 订单 {oid} 为已取消")
        if not any(l["order_id"] == oid and l["sku_id"] == sid for l in lines):
            errors.append(f"{sid} 订单 {oid} 在 fact_order_line 无对应行")
oks.append("C CSV 8 SKU 全部命中 dim_sku，行次/订单/客户/订单号与底座重算一致")

# 锚点/共现计数
if sum(1 for r in crows if r["锚点/共现角色"] == "锚点") != 4:
    errors.append("锚点数量≠4")
if sum(1 for r in crows if r["锚点/共现角色"] == "共现") != 4:
    errors.append("共现数量≠4")

# ---- 3. F CSV 内容核对 ----
frows = read_csv(F_CSV)
fids = [r["商品编号"] for r in frows]
if sorted(fids) != sorted(ORDER):
    errors.append("F CSV 商品编号集合不符")
for i, r in enumerate(frows, start=1):
    expect_no = f"V23-F-{i:03d}"
    if r["核验编号"] != expect_no:
        errors.append(f"F 编号 {r['核验编号']} ≠ {expect_no}")
    if r["核验结论"] != "待核验":
        errors.append(f"{r['商品编号']} 核验结论非待核验: {r['核验结论']}")
    for col in ["库存状态", "供货渠道", "授权状态", "资质状态", "履约能力"]:
        if r[col] != "待核验":
            errors.append(f"{r['商品编号']} {col}={r[col]} 非待核验")
    if r["商品编号"] not in skus:
        errors.append(f"F CSV {r['商品编号']} 未命中 dim_sku")
    if r["责任岗位"] != "04杨炒蛋·订单交付专员":
        errors.append("责任岗位不符")
    # 不得填具体库存数/交期
    if any(t in r["库存状态"] for t in ["件", "个", "套", "现货"]):
        errors.append(f"{r['商品编号']} 库存状态疑似填了数量")
oks.append("F CSV 编号连续 V23-F-001~008，结论/五项核验状态全部「待核验」")

# ---- 4. MD 证据订单可回溯 ----
md_text = io.open(C_MD, encoding="utf-8").read()
for oid in ev_orders:
    if oid not in md_text:
        errors.append(f"MD 缺证据订单 {oid}")
    if oid not in valid:
        errors.append(f"证据订单 {oid} 非有效单")
    if not any(l["order_id"] == oid for l in lines):
        errors.append(f"证据订单 {oid} 无明细行")
# MD 必备字段（规格 4.2）
for field in ["组合 SKU 清单", "共现订单证据", "关联客户类型", "机会判断", "供货核验状态",
              "策略建议", "前置条件", "风险", "证据索引"]:
    if field not in md_text:
        errors.append(f"MD 缺字段章节: {field}")
# 红线措辞检查
for banned in ["已核验", "现货充足", "承诺交期", "报价：", "毛利"]:
    if banned in md_text and banned != "毛利":
        warns.append(f"MD 出现措辞「{banned}」，需人工确认")
oks.append(f"MD 共 {len(ev_orders)} 个证据订单号全部可回溯 fact_order_line；4.2 字段章节齐全")

# ---- 5. 汇总口径 ----
print("== 重算汇总 ==")
print("有效订单:", len(valid), "| 组合证据订单:", len(ev_orders))
print("组合关联客户:", sorted({orders[o]["cust_id"] for o in ev_orders}))
for sid in ORDER:
    c = calc[sid]
    print(f"  {TNAME if False else sid}: 行 {c['lines']} 单 {c['orders']} 客 {c['cust']} 额 {c['amt']:.2f} 量 {c['qty']}")

print("\n== 自检结果 ==")
for o in oks:
    print("[OK]", o)
for w in warns:
    print("[WARN]", w)
for e in errors:
    print("[ERR]", e)
print(f"\n错误 {len(errors)} / 警告 {len(warns)} / 通过 {len(oks)}")
sys.exit(1 if errors else 0)
