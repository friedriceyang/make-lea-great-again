# -*- coding: utf-8 -*-
"""V2.4 E 商品供货核验 BOM 生成：18 个历史 SKU，编号 V24-F-001 起连续；无证据项一律待核验。"""
import csv, io, json, os

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
HERE = os.path.dirname(__file__)
RECON = os.path.join(HERE, "recon_cust0001.json")
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.4_首个真实客户解锁与销售验证战\04_供货核验"
OUT_CSV = os.path.join(OUT_DIR, "E_商品供货核验清单.csv")

with io.open(RECON, "r", encoding="utf-8") as f:
    d = json.load(f)

rows = []
for i, r in enumerate(d["sku_rows"], start=1):
    spec = r["spec"].strip() if r["spec"] else ""
    brand = r["brand"].strip() if r["brand"] else ""
    order_ids = ";".join(r["orders"])
    spec_val = spec if spec else "待核验（dim_sku 规格空）"
    brand_val = brand if brand and brand != "未披露" else "待核验（品牌未披露）"
    supply_price = r["supply_price"] if r["supply_price"] else ""
    ceiling = r["price_ceiling"] if r["price_ceiling"] else ""
    price_note = "supply_price/price_ceiling 均为空，价格依据待授权后补录；本轮不算毛利"
    pending = ("①库存数：实时可售库存/批次数量；②供货渠道：厂直/经销/代发及供应商归属；"
               "③授权状态：品牌/品类授权书及有效期；④资质状态：按品类要求的检测报告/认证；"
               "⑤履约能力：下单到交付周期、最小起订量、可发区域；⑥价格口径：" + price_note)
    risk = ("库存/渠道/授权/资质/履约/售后均无证据，未核实前不认定可供货、不承诺交期与可发区域；"
            "品类主数据未建（cat_name=其他不匹配）；规格/品牌/供货价/限价空态；成本未授权不算毛利；"
            "客户主体未核验、联系方式未授权，供货核验结论不构成对外承诺。")
    evidence = (f"fact_order_line.csv（{order_ids}，有效口径行）；fact_order.csv（订单状态/客户/日期/金额）；"
                "dim_sku.csv（sku_name/brand/cat_name/spec/channel_scope/sku_status/supply_price/price_ceiling）；"
                "dim_customer.csv（CUST-V2-0001）")
    rows.append({
        "核验编号": f"V24-F-{i:03d}",
        "商品编号": r["sku_id"],
        "商品名称": r["sku_name"],
        "规格": spec_val,
        "品牌": brand_val,
        "渠道": r["channel_scope"] or "待核验",
        "库存状态": "待核验",
        "供货渠道": "待核验",
        "授权状态": "待核验",
        "资质状态": "待核验",
        "售后": "待核验",
        "履约能力": "待核验",
        "核验结论": "待核验",
        "待补证据": pending,
        "风险": risk,
        "证据索引": evidence,
    })

fields = ["核验编号", "商品编号", "商品名称", "规格", "品牌", "渠道", "库存状态", "供货渠道",
          "授权状态", "资质状态", "售后", "履约能力", "核验结论", "待补证据", "风险", "证据索引"]

os.makedirs(OUT_DIR, exist_ok=True)
with io.open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

# 汇总
from collections import Counter
concl = Counter(r["核验结论"] for r in rows)
empty_price = sum(1 for r in d["sku_rows"] if not r["supply_price"] and not r["price_ceiling"])
summary = {
    "total": len(rows),
    "conclusion_dist": dict(concl),
    "empty_price_count": empty_price,
    "ids": [r["核验编号"] for r in rows],
    "csv_path": OUT_CSV,
}
with io.open(os.path.join(HERE, "e_bom_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
