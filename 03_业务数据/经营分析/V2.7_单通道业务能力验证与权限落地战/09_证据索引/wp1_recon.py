# -*- coding: utf-8 -*-
"""
V2.7 WP1 · 本地快照复算侦察（Python 3.13 仅标准库）
只读复算 V2.1 已入库四张快照的锚点计数，输出 wp1_recon.json。
不连接在线后台；不修改历史基线文件。
"""
import csv
import io
import os
import json
import collections
import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战")
DATA = os.path.join(V21, "02_迁入数据表")
OUT_JSON = os.path.join(BASE, "V2.7_单通道业务能力验证与权限落地战",
                        "09_证据索引", "wp1_recon.json")


def load(fn):
    with io.open(os.path.join(DATA, fn), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def amt(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main():
    fo = load("fact_order.csv")
    fl = load("fact_order_line.csv")
    sk = load("dim_sku.csv")
    cu = load("dim_customer.csv")

    jd = [o for o in fo if o["platform_channel"] == "JD"]
    jw = [o for o in fo if o["platform_channel"] == "JW"]
    eff = [o for o in fo if o["deliver_status"] != "已取消"]
    have_line = {r["order_id"] for r in fl}
    jw_no_detail = [o for o in jw if o["order_id"] not in have_line]
    jw_eff_no_detail = [o for o in jw_no_detail if o["deliver_status"] != "已取消"]

    anchors = {
        "fact_order": len(fo),
        "fact_order_jw": len(jw),
        "fact_order_jd": len(jd),
        "fact_order_valid": len(eff),
        "fact_order_valid_amt": round(sum(amt(o["order_amt"]) for o in eff), 2),
        "jd_orders": len(jd),
        "jd_amt": round(sum(amt(o["order_amt"]) for o in jd), 2),
        "jd_lines": sum(1 for r in fl if any(o["order_id"] == r["order_id"] for o in jd)),
        "jw_lines": sum(1 for r in fl if any(o["order_id"] == r["order_id"] for o in jw)),
        "fact_order_line": len(fl),
        "dim_sku": len(sk),
        "dim_customer": len(cu),
        "line_unit_empty": sum(1 for r in fl if not r["unit"].strip()),
        "sku_unit_empty": sum(1 for r in sk if not r["unit"].strip()),
        "sku_brand_undisclosed": sum(1 for r in sk if r["brand"].strip() == "未披露"),
        "sku_spec_empty": sum(1 for r in sk if not r["spec"].strip()),
        "sku_supply_price_empty": sum(1 for r in sk if not r["supply_price"].strip()),
        "sku_price_ceiling_empty": sum(1 for r in sk if not r["price_ceiling"].strip()),
        "jw_no_detail_all": len(jw_no_detail),
        "jw_valid_no_detail": len(jw_eff_no_detail),
        "customer_pending": sum(1 for c in cu if c["evidence_level"] == "待核实"),
    }

    recon = {
        "复算时间": datetime.datetime.now().isoformat(timespec="seconds"),
        "底座来源": r"V2.1_单源真实订单数据接入突破战\02_迁入数据表（只读）",
        "在线可达性": "本轮未发起登录会话，未代登录；在线可达性未验证，证据仅限本地快照与 V2.6 台账登记口径",
        "锚点": anchors,
        "口径说明": "有效口径剔除已取消单；JD 约 200 条为接入登记估值（登记 total 4,560 / 入库 4,360），底座内不可复算精确缺口；成本/价格字段全空，本轮不算毛利；联系人层级不等于交易主体。",
    }

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with io.open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(recon, f, ensure_ascii=False, indent=1)
    print(json.dumps(anchors, ensure_ascii=False, indent=1))
    print("->", OUT_JSON)


if __name__ == "__main__":
    main()
