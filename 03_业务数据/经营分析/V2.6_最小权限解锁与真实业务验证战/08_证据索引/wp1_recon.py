# -*- coding: utf-8 -*-
"""
V2.6 WP1 锚点复算（只读，Python 标准库）
从 V2.1 迁入底座与 V2.5 台账/供货/主体表实读复算，输出 wp1_recon.json。
不回写任何历史文件；计数供 A/B/E 产物引用。
"""
import csv
import io
import os
import json
import collections
import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表")
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战", "08_证据索引", "wp1_recon.json")


def load(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cust = load(os.path.join(V21, "dim_customer.csv"))
    sku = load(os.path.join(V21, "dim_sku.csv"))
    order = load(os.path.join(V21, "fact_order.csv"))
    line = load(os.path.join(V21, "fact_order_line.csv"))

    valid = [r for r in order if r["deliver_status"] != "已取消"]
    valid_amt = round(sum(float(r["order_amt"] or 0) for r in valid), 2)

    lines_by_order = collections.defaultdict(list)
    for l in line:
        lines_by_order[l["order_id"]].append(l)

    jw_valid = [r for r in valid if r["platform_channel"] == "JW"]
    jw_nodet = [r for r in jw_valid if not lines_by_order.get(r["order_id"])]
    jd_all = [r for r in order if r["platform_channel"] == "JD"]

    anchors = {
        "dim_customer": len(cust),
        "dim_sku": len(sku),
        "fact_order": len(order),
        "fact_order_line": len(line),
        "fact_order_valid": len(valid),
        "fact_order_valid_amt": valid_amt,
        "jw_valid": len(jw_valid),
        "jw_valid_no_detail": len(jw_nodet),
        "jd_all": len(jd_all),
        "jd_registered_total_estimate": 4560,
        "jd_gap_estimate": 4560 - len(jd_all),
        "line_unit_empty": sum(1 for l in line if not (l["unit"] or "").strip()),
        "sku_unit_empty": sum(1 for s in sku if not (s["unit"] or "").strip()),
        "sku_supply_price_empty": sum(1 for s in sku if not (s["supply_price"] or "").strip()),
        "sku_price_ceiling_empty": sum(1 for s in sku if not (s["price_ceiling"] or "").strip()),
        "sku_brand_undisclosed": sum(1 for s in sku if (s["brand"] or "").strip() == "未披露"),
        "sku_spec_empty": sum(1 for s in sku if not (s["spec"] or "").strip()),
    }

    # V2.5 侧台账/供货/主体计数
    entity = load(os.path.join(V25, "01_客户主体主数据", "customer_entity.csv"))
    c_list = load(os.path.join(V25, "01_客户主体主数据", "C_客户主体核验清单.csv"))
    merge = load(os.path.join(V25, "01_客户主体主数据", "归并裁决清单.csv"))
    supply = load(os.path.join(V25, "04_供货能力库", "supply_capability.csv"))
    h_ev = load(os.path.join(V25, "04_供货能力库", "H_供应商及供货证据索引.csv"))
    approval = load(os.path.join(V25, "05_业务授权体系", "J_审批台账.csv"))

    v25 = {
        "entity_total": len(entity),
        "entity_pending": sum(1 for r in entity if r["核验状态"] == "待核验"),
        "c_list_total": len(c_list),
        "merge_total": len(merge),
        "supply_total": len(supply),
        "supply_pending": sum(1 for r in supply if r["核验状态"] == "待核验"),
        "h_evidence_total": len(h_ev),
        "approval_total": len(approval),
        "approval_pending": sum(1 for r in approval if r["审批状态"] == "待审批"),
    }

    # 品类候选：F 表 C99「其他待分类」计入待分类，其余规则桶计命中
    fcat = load(os.path.join(V25, "03_单位及品类主数据", "F_品类主数据.csv"))
    cat_pending = sum(int(r["覆盖 SKU 数"] or 0) for r in fcat if r["品类名称"] == "其他待分类")
    cat_matched = sum(int(r["覆盖 SKU 数"] or 0) for r in fcat if r["品类名称"] != "其他待分类")
    v25["cat_rule_matched"] = cat_matched
    v25["cat_pending"] = cat_pending

    result = {
        "复算时间": datetime.datetime.now().isoformat(timespec="seconds"),
        "底座来源": "V2.1_单源真实订单数据接入突破战\\02_迁入数据表（只读）",
        "锚点": anchors,
        "V2.5 台账计数": v25,
        "口径说明": "JD 约 200 条为接入登记估值（4,560-4,360），底座内不可复算精确缺口；品类命中/待分类按 V2.5 F 规则候选口径（C99 其他待分类计待分类）；成本/价格字段全空未取得授权。",
    }
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(json.dumps(anchors, ensure_ascii=False))
    print(json.dumps(v25, ensure_ascii=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
