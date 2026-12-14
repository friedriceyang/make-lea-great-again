# -*- coding: utf-8 -*-
"""
V2.1 单源真实订单接入 · 基线表重建脚本（可重跑、幂等）
从 01_原始数据 只读源文件重建 10 张基线表 CSV 到 02_迁入数据表。
表头逐列对齐 P0 基线；后四张无源表（opportunity/follow_task/alert/hist_purchase）保留表头空表。
仅使用标准库；CSV 一律 UTF-8 BOM（utf-8-sig）。
"""
import csv
import json
import os
import re
import datetime
import collections

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
RAW = os.path.join(ROOT, "01_原始数据")
TBL = os.path.join(ROOT, "02_迁入数据表")
SCR = os.path.join(ROOT, "03_底稿与脚本")
TS = "2026-11-28 00:00:00"
BASE_DATE = datetime.date(2026, 11, 28)

# ---------- 表头（逐列对齐 P0，禁止增删列） ----------
HEADERS = {
    "dim_customer": ["cust_id", "cust_name", "cust_short_name", "cust_type", "province", "city",
                     "parent_cust_id", "merge_flag", "owner_sales_id", "first_deal_date", "last_deal_date",
                     "avg_interval_days", "cat_cnt", "m_score", "f_score", "r_score", "cfr_score", "cust_tier",
                     "tier_tags", "cust_status", "credit_days", "data_source", "evidence_level", "updated_at"],
    "fact_order": ["order_id", "order_no_platform", "platform_channel", "cust_id", "order_date", "promise_days",
                   "sign_date", "order_amt", "amt_kind", "tax_amt", "deliver_status", "cancel_reason", "return_flag",
                   "ar_due_date", "ar_paid_date", "sales_id", "opp_id", "project_no", "data_source",
                   "evidence_level", "updated_at"],
    "fact_order_line": ["line_id", "order_id", "sku_id", "qty", "unit", "unit_price", "line_amt", "discount_rate",
                        "cat_id", "batch_no", "updated_at"],
    "dim_sku": ["sku_id", "sku_code_jd", "sku_code_jw", "sku_name", "brand", "cat_id", "cat_name", "spec", "unit",
                "pkg_qty", "supply_price", "price_ceiling", "channel_scope", "sku_status", "updated_at"],
    "fact_sales_perf": ["perf_id", "period_type", "period_start", "period_end", "sales_id", "platform_channel",
                         "target_amt", "actual_amt", "amt_kind", "order_cnt", "cust_cnt", "tgt_ach_rate", "gap_amt",
                         "data_source", "updated_at"],
    "fact_opportunity": ["opp_id", "opp_name", "cust_id", "cust_name_raw", "region", "source_channel", "source_url",
                         "notice_date", "deadline", "budget_amt", "cat_id", "opp_grade", "opp_status",
                         "purchase_method", "stage", "stage_enter_date", "last_advance_date", "owner_role", "next_action",
                         "action_deadline", "risk_desc", "verify_status", "evidence_level", "project_no", "agency_name",
                         "updated_at"],
    "fact_follow_task": ["task_id", "opp_id", "cust_id", "task_content", "owner_role", "task_priority", "due_date",
                         "exec_status", "task_result", "fail_reason", "created_at", "closed_at"],
    "fact_alert": ["alert_id", "alert_level", "rule_id", "object_type", "object_id", "trigger_value", "threshold_value",
                   "impact_amt", "impact_desc", "owner_role", "action_desc", "review_date", "alert_status",
                   "triggered_at", "closed_at"],
    "fact_data_quality": ["issue_id", "table_name", "field_name", "rule_id", "issue_type", "severity", "error_count",
                          "sample_desc", "action_desc", "owner_role", "issue_status", "detected_at", "closed_at"],
    "fact_hist_purchase": ["hist_id", "cust_id", "purchase_time_text", "purchase_cat", "project_name", "amt_kind_tag",
                           "amt_text", "amt_value", "amt_unit", "supplier_name", "source_url", "evidence_level",
                           "belong_entity", "remark", "updated_at"],
}

# 状态枚举（前端 bundle 已核实 salesOrderStatusList）
STATE_MAP = {10: "待发货", 30: "待发货", 20: "在途", 40: "在途", 50: "已签收", -10: "已取消"}
PROVINCES = ["北京", "天津", "上海", "重庆", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", "江苏", "浙江",
             "安徽", "福建", "江西", "山东", "河南", "湖北", "湖南", "广东", "广西", "海南", "四川", "贵州", "云南",
             "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
MUNI = {"北京", "天津", "上海", "重庆"}


def money(v):
    """归一化为元、2 位小数字符串；空值留空。"""
    if v is None or str(v).strip() == "":
        return ""
    return f"{round(float(str(v).replace(',', '').strip()), 2):.2f}"


def parse_dt_utc8(s):
    """UTC ISO → 东八区 datetime；失败返回 None。"""
    if not s:
        return None
    try:
        dt = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return dt
        return dt.astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    except ValueError:
        return None


def parse_dt_local(s):
    """本地时间字符串 → datetime；失败返回 None。"""
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(str(s).strip(), fmt)
        except ValueError:
            continue
    return None


def parse_addr(addr):
    """从地址解析省/市；剥前导 null；前缀未命中时全文检索省份回推城市；未识别留空（标待核验）。"""
    if not addr:
        return "", ""
    s = str(addr).strip()
    while s.startswith("null"):
        s = s[4:].strip("·-－ ")
    prov, rest = "", s
    for p in PROVINCES:
        if s.startswith(p):
            prov, rest = p, s[len(p):].lstrip("·-－ ")
            break
    if not prov:
        for p in PROVINCES:
            idx = s.find(p)
            if idx >= 0:
                prov = p
                before, rest = s[:idx], s[idx + len(p):].lstrip("·-－ ")
                m = re.search(r"([\u4e00-\u9fa5]{2,15}?(?:市|州|盟|地区|县))$", before)
                if m:
                    return prov, m.group(1)
                break
    if not prov:
        return "", ""
    if prov in MUNI:
        return prov, prov
    m = re.match(r"([\u4e00-\u9fa5]{2,15}?(?:市|州|盟|地区|县))", rest)
    city = m.group(1) if m else ""
    return prov, city


def main():
    os.makedirs(TBL, exist_ok=True)
    os.makedirs(SCR, exist_ok=True)

    # ---------- 读取原始数据（只读） ----------
    jw_meta = json.load(open(os.path.join(RAW, "jw_orders_raw.json"), encoding="utf-8"))
    jw_rows = jw_meta["rows"]
    jd_lines = [x for x in open(os.path.join(RAW, "jd_orders_raw.jsonl"), encoding="utf-8").read().splitlines() if x.strip()]
    jd_raw = [json.loads(x) for x in jd_lines]
    # 按主键 id 去重，保留首条
    jd_rows = {}
    for r in jd_raw:
        jd_rows.setdefault(r["id"], r)
    jd_rows = list(jd_rows.values())

    jw_details = {}
    for x in open(os.path.join(RAW, "jw_details.jsonl"), encoding="utf-8").read().splitlines():
        if not x.strip():
            continue
        d = json.loads(x)
        jw_details[d["order_id"]] = d

    # ---------- 客户建档 ----------
    contact_key_to_cid = {}
    cust_records = {}          # cid → dict
    cust_snapshot = {}         # cid → [原始快照...]
    cid_seq = 0

    def get_cid(name, phone, channel, raw):
        nonlocal cid_seq
        key = (str(name or "").strip(), str(phone or "").strip())
        if key in contact_key_to_cid:
            cid = contact_key_to_cid[key]
        else:
            cid_seq += 1
            cid = "CUST-V2-%04d" % cid_seq
            contact_key_to_cid[key] = cid
            prov, city = parse_addr(raw.get("address") or raw.get("detailAddress"))
            cust_records[cid] = {"cust_id": cid, "cust_name": key[0], "cust_short_name": key[1],
                                 "cust_type": "其他", "province": prov, "city": city, "parent_cust_id": "",
                                 "merge_flag": "N", "owner_sales_id": "110", "first_deal_date": "",
                                 "last_deal_date": "", "avg_interval_days": "", "cat_cnt": "", "m_score": "",
                                 "f_score": "", "r_score": "", "cfr_score": "", "cust_tier": "", "tier_tags": "",
                                 "cust_status": "有效", "credit_days": "", "data_source": "G采通",
                                 "evidence_level": "待核实", "updated_at": TS}
            cust_snapshot[cid] = []
        snap = {"channel": channel, "name": key[0], "phone": key[1],
                "address": raw.get("address") or raw.get("detailAddress") or "",
                "email": raw.get("email") or "",
                "serverCompanyName": raw.get("serverCompanyName") or "",
                "realServiceProviderName": raw.get("realServiceProviderName") or "",
                "shopName": raw.get("shopName") or "",
                "projectName": raw.get("projectName") or ""}
        cust_snapshot[cid].append(snap)
        return cid

    # ---------- 订单头 ----------
    orders = []
    order_by_id = {}
    flag_snap = {}            # 订单级原始状态/退货标记快照（待核实口径留痕）
    # 收集客户首末成交日期（非取消）
    cust_dates = collections.defaultdict(list)

    def status_map(state):
        return STATE_MAP.get(state, "待核实")

    for r in jw_rows:
        cid = get_cid(r.get("name"), r.get("phone"), "JW", r)
        otime = parse_dt_local(r.get("orderTime"))
        order_date = otime.strftime("%Y-%m-%d") if otime else ""
        dtime = parse_dt_local(r.get("deliveryTime"))
        sign_date = dtime.strftime("%Y-%m-%d") if dtime else ""
        state = r.get("state")
        ret_flag = "Y" if str(r.get("salesReturnFlag")) == "1" else "N"
        oid = "ORD-JW-%s" % r["id"]
        rec = {"order_id": oid, "order_no_platform": str(r.get("targetOrderCode") or ""),
               "platform_channel": "JW", "cust_id": cid, "order_date": order_date, "promise_days": "",
               "sign_date": sign_date, "order_amt": money(r.get("orderPrice")), "amt_kind": "DEAL", "tax_amt": "",
               "deliver_status": status_map(state), "cancel_reason": "", "return_flag": ret_flag,
               "ar_due_date": "", "ar_paid_date": "", "sales_id": "110", "opp_id": "", "project_no": "",
               "data_source": "G采通", "evidence_level": "待核实", "updated_at": TS, "_state": state,
               "_order_dt": otime}
        orders.append(rec)
        order_by_id[oid] = rec
        flag_snap[oid] = {"channel": "JW", "salesReturnFinishFlag": r.get("salesReturnFinishFlag"),
                          "salesReturnState": r.get("salesReturnState"), "returnState": r.get("returnState"),
                          "sourceType": r.get("sourceType")}
        if state != -10 and order_date:
            cust_dates[cid].append(order_date)

    for r in jd_rows:
        cid = get_cid(r.get("jdReciverName"), r.get("mobile"), "JD", r)
        otime = parse_dt_utc8(r.get("orderTime"))
        order_date = otime.strftime("%Y-%m-%d") if otime else ""
        ftime = parse_dt_utc8(r.get("orderFinishTime"))
        sign_date = ftime.strftime("%Y-%m-%d") if ftime else ""
        state = r.get("state")
        ret_flag = "Y" if str(r.get("salesReturnFlag")) == "1" else "N"
        oid = "ORD-JD-%s" % r["id"]
        rec = {"order_id": oid, "order_no_platform": str(r.get("jdOrderId") or ""),
               "platform_channel": "JD", "cust_id": cid, "order_date": order_date, "promise_days": "",
               "sign_date": sign_date, "order_amt": money(r.get("orderPrice")), "amt_kind": "DEAL", "tax_amt": "",
               "deliver_status": status_map(state), "cancel_reason": "", "return_flag": ret_flag,
               "ar_due_date": "", "ar_paid_date": "", "sales_id": "110", "opp_id": "", "project_no": "",
               "data_source": "G采通", "evidence_level": "待核实", "updated_at": TS, "_state": state,
               "_order_dt": otime}
        orders.append(rec)
        order_by_id[oid] = rec
        flag_snap[oid] = {"channel": "JD", "salesReturnFinishFlag": r.get("salesReturnFinishFlag"),
                          "payState": r.get("payState"), "settleState": r.get("settleState"),
                          "payChannel": r.get("payChannel")}
        if state != -10 and order_date:
            cust_dates[cid].append(order_date)

    # 回填客户首末成交日期（非取消）
    for cid, dates in cust_dates.items():
        if dates:
            cust_records[cid]["first_deal_date"] = min(dates)
            cust_records[cid]["last_deal_date"] = max(dates)

    # ---------- SKU 建档 ----------
    sku_records = {}
    sku_snapshot = {}

    def ensure_sku(sku_id, code_jd, code_jw, name, unit, channel, cost_raw):
        if sku_id not in sku_records:
            sku_records[sku_id] = {"sku_id": sku_id, "sku_code_jd": code_jd, "sku_code_jw": code_jw,
                                   "sku_name": str(name or ""), "brand": "未披露", "cat_id": "未分类",
                                   "cat_name": "其他不匹配", "spec": "", "unit": str(unit or ""), "pkg_qty": "",
                                   "supply_price": "", "price_ceiling": "", "channel_scope": channel,
                                   "sku_status": "待核", "updated_at": TS}
            sku_snapshot[sku_id] = {"channel": channel, "raw_cost": cost_raw}
        else:
            # 跨渠道不并码；同渠道重复出现时保留首条名称，成本快照追加留痕
            if cost_raw:
                sku_snapshot[sku_id].setdefault("cost_history", []).append(cost_raw)

    # ---------- 订单行 ----------
    lines = []
    line_seq = 0

    def add_line(order_id, sku_id, qty, unit, unit_price):
        nonlocal line_seq
        line_seq += 1
        q = float(qty) if qty is not None and str(qty).strip() != "" else 0.0
        p = float(unit_price) if unit_price is not None and str(unit_price).strip() != "" else 0.0
        line_amt = round(q * p, 2)
        lines.append({"line_id": "LINE-%07d" % line_seq, "order_id": order_id, "sku_id": sku_id,
                      "qty": str(int(q)) if q == int(q) else str(q), "unit": str(unit or ""),
                      "unit_price": f"{p:.2f}", "line_amt": f"{line_amt:.2f}", "discount_rate": "0",
                      "cat_id": "未分类", "batch_no": "", "updated_at": TS})

    # JD 内嵌 items 全部
    for r in jd_rows:
        oid = "ORD-JD-%s" % r["id"]
        for it in (r.get("jdPtradeOrderItems") or []):
            sku_id = "SKU-JD-%s" % it["skuId"]
            ensure_sku(sku_id, str(it["skuId"]), "", it.get("skuName"), it.get("skuUnit"), "JD",
                       {"purchasePrice": it.get("purchasePrice"), "header_purchasePrice": r.get("purchasePrice")})
            add_line(oid, sku_id, it.get("num"), it.get("skuUnit"), it.get("jdPrice"))

    # JW 仅 451 条详情订单
    for did, d in jw_details.items():
        oid = "ORD-JW-%s" % did
        for it in (d.get("items") or []):
            sku_id = "SKU-JW-%s" % it.get("targetSkuId")
            ensure_sku(sku_id, "", str(it.get("targetSkuId") or ""), it.get("name"), it.get("unit"), "JW",
                       {"settlementPrice": (d.get("allocationInfo") or {}).get("settlementPrice")})
            add_line(oid, sku_id, it.get("num"), it.get("unit"), it.get("price"))

    # ---------- fact_sales_perf：月×渠道 有效口径（剔除 -10） ----------
    perf = []
    perf_full = {}   # 全口径备查，不进实绩位
    agg = collections.defaultdict(lambda: {"amt": 0.0, "orders": 0, "custs": set()})
    agg_full = collections.defaultdict(lambda: {"amt": 0.0, "orders": 0, "custs": set()})
    for rec in orders:
        if not rec["order_date"]:
            continue
        ym = rec["order_date"][:7]
        ch = rec["platform_channel"]
        amt = float(rec["order_amt"]) if rec["order_amt"] else 0.0
        agg_full[(ym, ch)]["amt"] += amt
        agg_full[(ym, ch)]["orders"] += 1
        agg_full[(ym, ch)]["custs"].add(rec["cust_id"])
        if rec["_state"] != -10:
            agg[(ym, ch)]["amt"] += amt
            agg[(ym, ch)]["orders"] += 1
            agg[(ym, ch)]["custs"].add(rec["cust_id"])

    def month_end(ym):
        y, m = int(ym[:4]), int(ym[5:7])
        nxt = datetime.date(y + (m // 12), (m % 12) + 1, 1)
        return (nxt - datetime.timedelta(days=1)).strftime("%Y-%m-%d")

    perf_seq = 0
    for (ym, ch), v in sorted(agg.items()):
        perf_seq += 1
        perf.append({"perf_id": "PERF-%03d" % perf_seq, "period_type": "月", "period_start": ym + "-01",
                     "period_end": month_end(ym), "sales_id": "110", "platform_channel": ch, "target_amt": "",
                     "actual_amt": f"{round(v['amt'], 2):.2f}", "amt_kind": "DEAL", "order_cnt": str(v["orders"]),
                     "cust_cnt": str(len(v["custs"])), "tgt_ach_rate": "", "gap_amt": "", "data_source": "G采通",
                     "updated_at": TS})
    for (ym, ch), v in sorted(agg_full.items()):
        perf_full["%s|%s" % (ym, ch)] = {"period": ym, "channel": ch, "actual_amt_full": round(v["amt"], 2),
                                         "order_cnt_full": v["orders"], "cust_cnt_full": len(v["custs"])}
    perf_full["_grand_total"] = {
        "actual_amt_full": round(sum(v["amt"] for v in agg_full.values()), 2),
        "order_cnt_full": sum(v["orders"] for v in agg_full.values()),
        "cust_cnt_full": len({c for v in agg_full.values() for c in v["custs"]})}

    # ---------- 写 CSV ----------
    def write_table(name, records):
        p = os.path.join(TBL, name + ".csv")
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=HEADERS[name], extrasaction="ignore")
            w.writeheader()
            for rec in records:
                w.writerow(rec)

    write_table("dim_customer", [cust_records[c] for c in sorted(cust_records)])
    write_table("fact_order", [{k: v for k, v in r.items() if not k.startswith("_")} for r in orders])
    write_table("fact_order_line", lines)
    write_table("dim_sku", [sku_records[s] for s in sorted(sku_records)])
    write_table("fact_sales_perf", perf)
    # 无源空表：保留表头
    for empty in ["fact_opportunity", "fact_follow_task", "fact_alert", "fact_data_quality", "fact_hist_purchase"]:
        write_table(empty, [])

    # ---------- 快照 JSON ----------
    json.dump(cust_snapshot, open(os.path.join(SCR, "contact_raw_snapshot.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(sku_snapshot, open(os.path.join(SCR, "sku_cost_snapshot.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(perf_full, open(os.path.join(SCR, "perf_full_caliber.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(flag_snap, open(os.path.join(SCR, "order_flag_snapshot.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    summary = {
        "orders_jw": sum(1 for r in orders if r["platform_channel"] == "JW"),
        "orders_jd": sum(1 for r in orders if r["platform_channel"] == "JD"),
        "orders_total": len(orders), "order_lines": len(lines), "customers": len(cust_records),
        "skus": len(sku_records), "perf_rows": len(perf),
    }
    json.dump(summary, open(os.path.join(SCR, "build_summary.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
