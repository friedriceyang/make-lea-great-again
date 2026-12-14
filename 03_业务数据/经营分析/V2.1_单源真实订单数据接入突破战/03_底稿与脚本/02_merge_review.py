# -*- coding: utf-8 -*-
"""02杨炒粉·客户研究员：V2.1 联系人归并核验（只读复核，不修改任何迁入表）。
读取 contact_raw_snapshot.json、02_迁入数据表/*.csv、P0 dim_customer.csv，
输出统计 JSON 供 04_证据索引 清单与说明定稿。
"""
import csv, json, os, re, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
SCR = os.path.join(BASE, "03_底稿与脚本")
TBL = os.path.join(BASE, "02_迁入数据表")
P0 = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\01_迁入数据表\dim_customer.csv"

PROV = ["北京","天津","上海","重庆","河北","山西","内蒙古","辽宁","吉林","黑龙江","江苏","浙江",
        "安徽","福建","江西","山东","河南","湖北","湖南","广东","广西","海南","四川","贵州","云南",
        "西藏","陕西","甘肃","青海","宁夏","新疆"]

def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def main():
    snap = json.load(open(os.path.join(SCR, "contact_raw_snapshot.json"), encoding="utf-8"))
    orders = load_csv(os.path.join(TBL, "fact_order.csv"))
    cust_rows = {r["cust_id"]: r for r in load_csv(os.path.join(TBL, "dim_customer.csv"))}
    p0 = load_csv(P0)

    # ---- 订单按 cust_id 归集 ----
    ord_by_cust = collections.defaultdict(list)
    for o in orders:
        ord_by_cust[o["cust_id"]].append(o)

    result = {}

    # ---- 1. 快照结构与归并键复核 ----
    per_channel_keys = {"JW": collections.defaultdict(set), "JD": collections.defaultdict(set)}
    cust_channel = {}
    mixed_channel = []
    key_mismatch_in_cust = []   # 同一 cust_id 内出现多套归并键
    snap_rec_cnt = 0
    snap_channels = collections.Counter()
    snap_by_channel_contacts = {"JW": set(), "JD": set()}

    for cid, recs in snap.items():
        snap_rec_cnt += len(recs)
        channels = {r["channel"] for r in recs}
        cust_channel[cid] = channels
        if len(channels) > 1:
            mixed_channel.append(cid)
        keys = {(r["channel"], (r["name"] or "").strip(), (r["phone"] or "").strip()) for r in recs}
        if len({(k[1], k[2]) for k in keys}) > 1:
            key_mismatch_in_cust.append(cid)
        for r in recs:
            ch = r["channel"]
            snap_channels[ch] += 1
            snap_by_channel_contacts[ch].add(cid)
            per_channel_keys[ch][((r["name"] or "").strip(), (r["phone"] or "").strip())].add(cid)

    # 同键多号：同一 (channel,name,phone) 对应 >1 个 cust_id
    same_key_multi = {"JW": [], "JD": []}
    for ch in ("JW", "JD"):
        for key, cids in per_channel_keys[ch].items():
            if len(cids) > 1:
                same_key_multi[ch].append({"name": key[0], "phone": key[1], "cust_ids": sorted(cids)})

    result["snapshot"] = {
        "contacts": len(snap),
        "records": snap_rec_cnt,
        "records_by_channel": dict(snap_channels),
        "contacts_by_channel": {ch: len(v) for ch, v in snap_by_channel_contacts.items()},
        "mixed_channel_cust": mixed_channel,
        "key_mismatch_in_cust": key_mismatch_in_cust,
        "same_key_multi_cust": same_key_multi,
    }

    # ---- 2. 同名不同号（联系人层级，非主体重复）----
    name_groups = {"JW": collections.defaultdict(set), "JD": collections.defaultdict(set)}
    for ch in ("JW", "JD"):
        for (name, phone), cids in per_channel_keys[ch].items():
            name_groups[ch][name].add(phone)
    surname_pat = re.compile(r"^[一-龥]{1,2}(先生|女士|小姐|同志|老师)$")
    same_name_diff_phone = {"JW": [], "JD": []}
    for ch in ("JW", "JD"):
        for name, phones in name_groups[ch].items():
            if len(phones) > 1:
                # 涉及联系人与订单数
                cids = {cid for (n, p), cs in per_channel_keys[ch].items() if n == name for cid in cs}
                ord_cnt = sum(len(ord_by_cust[c]) for c in cids)
                same_name_diff_phone[ch].append({
                    "name": name, "phone_cnt": len(phones),
                    "contact_cnt": len(cids), "order_cnt": ord_cnt,
                    "surname_style": bool(surname_pat.match(name)),
                    "cust_ids": sorted(cids),
                })
    for ch in ("JW", "JD"):
        same_name_diff_phone[ch].sort(key=lambda x: -x["order_cnt"])
    result["same_name_diff_phone"] = {
        "JW": same_name_diff_phone["JW"], "JD": same_name_diff_phone["JD"],
        "JW_group_cnt": len(same_name_diff_phone["JW"]),
        "JD_group_cnt": len(same_name_diff_phone["JD"]),
        "JW_contact_cnt": sum(g["contact_cnt"] for g in same_name_diff_phone["JW"]),
        "JD_contact_cnt": sum(g["contact_cnt"] for g in same_name_diff_phone["JD"]),
        "JW_order_cnt": sum(g["order_cnt"] for g in same_name_diff_phone["JW"]),
        "JD_order_cnt": sum(g["order_cnt"] for g in same_name_diff_phone["JD"]),
        "JW_surname_groups": [g["name"] for g in same_name_diff_phone["JW"] if g["surname_style"]],
        "JD_surname_groups": [g["name"] for g in same_name_diff_phone["JD"] if g["surname_style"]],
    }

    # ---- 3. 跨渠道完全一致 ----
    jw_keys = {k for k, cs in per_channel_keys["JW"].items()}
    jd_keys = {k for k, cs in per_channel_keys["JD"].items()}
    cross = sorted(jw_keys & jd_keys)
    cross_detail = []
    for name, phone in cross:
        jw_cids = sorted(per_channel_keys["JW"][(name, phone)])
        jd_cids = sorted(per_channel_keys["JD"][(name, phone)])
        cross_detail.append({"name": name, "phone": phone, "jw_cust": jw_cids, "jd_cust": jd_cids})
    result["cross_channel"] = {"exact_match_cnt": len(cross), "detail": cross_detail}

    # ---- 4. 跨渠道同单位线索（文本相似，仅线索不并码）----
    def norm_addr(a):
        if not a: return ""
        s = re.sub(r"[\s'’\"（）()·\-－]", "", str(a))
        return s
    addr_jw, addr_jd = collections.defaultdict(set), collections.defaultdict(set)
    comp_jw, comp_jd = collections.defaultdict(set), collections.defaultdict(set)
    proj_jw, proj_jd = set(), set()
    for cid, recs in snap.items():
        for r in recs:
            ch = r["channel"]
            na = norm_addr(r.get("address"))
            if na:
                (addr_jw if ch == "JW" else addr_jd)[na].add(cid)
            comp = (r.get("serverCompanyName") or "").strip()
            if comp:
                (comp_jw if ch == "JW" else comp_jd)[comp].add(cid)
            pn = (r.get("projectName") or "").strip()
            if pn:
                (proj_jw if ch == "JW" else proj_jd).add(pn)
    addr_both = sorted(set(addr_jw) & set(addr_jd))
    comp_both = sorted(set(comp_jw) & set(comp_jd))
    result["cross_channel_clues"] = {
        "same_address_both_cnt": len(addr_both),
        "same_address_samples": [{"addr": a, "jw": sorted(addr_jw[a])[:3], "jd": sorted(addr_jd[a])[:3]} for a in addr_both[:20]],
        "same_serverCompanyName_both_cnt": len(comp_both),
        "same_serverCompanyName_samples": [{"comp": c, "jw": sorted(comp_jw[c])[:3], "jd": sorted(comp_jd[c])[:3]} for c in comp_both[:20]],
        "projectName_overlap_cnt": len(proj_jw & proj_jd),
        "projectName_overlap": sorted(proj_jw & proj_jd)[:20],
    }

    # ---- 5. 与 P0 既有档案比对 ----
    p0_keywords = {
        "CUST-001": ["自然资源", "部机关", "阜内", "西城"],
        "CUST-002": ["宁波", "高新", "公安", "分局", "玉兰路"],
    }
    p0_hits = {k: [] for k in p0_keywords}
    for cid, recs in snap.items():
        blob = " ".join([(r.get("name") or "") + " " + (r.get("address") or "") + " " +
                         (r.get("projectName") or "") + " " + (r.get("serverCompanyName") or "") + " " +
                         (r.get("realServiceProviderName") or "") + " " + (r.get("shopName") or "")
                         for r in recs])
        for pid, kws in p0_keywords.items():
            hit = [kw for kw in kws if kw in blob]
            if hit:
                p0_hits[pid].append({"cust_id": cid, "hit_keywords": hit,
                                     "name": recs[0].get("name"), "address": recs[0].get("address"),
                                     "projectName": recs[0].get("projectName"),
                                     "serverCompanyName": recs[0].get("serverCompanyName")})
    result["p0_compare"] = {"p0_archive": [{"cust_id": r["cust_id"], "cust_name": r["cust_name"],
                                            "province": r["province"], "city": r["city"]} for r in p0],
                            "keyword_hits": p0_hits}

    # ---- 6. 单位抬头线索 ----
    org_pat = re.compile(r"公司|局|部|学院|医院|中心|大队|武装部|热力|物业|委员会|政府|学校|银行|派出所|中队|支队|园区|管理处|研究院|研究所|服务站|经营部|商店|经销处|站|厂|店|宾馆|招待所|指挥部|连队|营|连|排")
    personal_surname = re.compile(r"^[一-龥]{1,2}(先生|女士|小姐|同志|老师)$")
    unit_header, personal = [], []
    for cid, recs in snap.items():
        name = (recs[0].get("name") or "").strip()
        ch = recs[0]["channel"]
        addr = (recs[0].get("address") or "").strip()
        comp = (recs[0].get("serverCompanyName") or "").strip()
        if org_pat.search(name):
            unit_header.append({"cust_id": cid, "channel": ch, "name": name, "address": addr,
                                "serverCompanyName": comp, "order_cnt": len(ord_by_cust[cid])})
        else:
            personal.append({"cust_id": cid, "channel": ch, "name": name,
                             "surname_style": bool(personal_surname.match(name))})
    result["unit_header"] = {
        "unit_name_cnt": len(unit_header),
        "personal_cnt": len(personal),
        "personal_surname_cnt": sum(1 for p in personal if p["surname_style"]),
        "unit_list": sorted(unit_header, key=lambda x: (x["channel"], x["cust_id"])),
    }

    # ---- 7. 地区与字段完整性（与 dim_customer 表对账）----
    prov_empty, city_empty, table_mismatch = [], [], []
    for cid, row in cust_rows.items():
        if not row["province"].strip():
            prov_empty.append(cid)
        if not row["city"].strip():
            city_empty.append(cid)
    # 快照地址空值统计
    field_nonempty = collections.Counter()
    field_total = 0
    for cid, recs in snap.items():
        for r in recs:
            field_total += 1
            for f in ("address", "email", "serverCompanyName", "realServiceProviderName", "shopName", "projectName"):
                if (r.get(f) or "").strip():
                    field_nonempty[f] += 1
    result["region"] = {
        "province_empty_cnt": len(prov_empty), "province_empty_ids": prov_empty,
        "city_empty_cnt": len(city_empty),
        "table_rows": len(cust_rows),
        "field_nonempty_records": dict(field_nonempty), "snapshot_records": field_total,
    }

    # ---- 8. 复购试算（联系人层级，非主体口径）----
    repurchase = []
    noncancel_total = 0
    for cid, olist in ord_by_cust.items():
        valid = [o for o in olist if o["deliver_status"] != "已取消"]
        noncancel_total += len(valid)
        if len(valid) >= 2:
            repurchase.append({"cust_id": cid, "order_cnt": len(olist), "valid_cnt": len(valid)})
    result["repurchase_contact_level"] = {
        "contact_cnt": len(snap),
        "noncancel_order_cnt": noncancel_total,
        "repurchase_contact_cnt": len(repurchase),
        "repurchase_order_cnt": sum(r["valid_cnt"] for r in repurchase),
        "top": sorted(repurchase, key=lambda x: -x["valid_cnt"])[:20],
    }

    # ---- 9. 快照记录数 vs fact_order 对账 ----
    snap_order_cnt = sum(len(v) for v in snap.values())
    result["reconcile"] = {"snapshot_records": snap_order_cnt, "fact_order_rows": len(orders),
                           "diff": snap_order_cnt - len(orders)}

    out = os.path.join(SCR, "02_merge_review_result.json")
    json.dump(result, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 摘要打印
    s = result["snapshot"]
    print("contacts:", s["contacts"], "records:", s["records"], s["records_by_channel"])
    print("mixed_channel:", len(s["mixed_channel_cust"]), "key_mismatch:", len(s["key_mismatch_in_cust"]))
    print("same_key_multi JW:", len(s["same_key_multi_cust"]["JW"]), "JD:", len(s["same_key_multi_cust"]["JD"]))
    n = result["same_name_diff_phone"]
    print("same-name groups JW:", n["JW_group_cnt"], "JD:", n["JD_group_cnt"],
          "| orders JW:", n["JW_order_cnt"], "JD:", n["JD_order_cnt"])
    print("cross exact match:", result["cross_channel"]["exact_match_cnt"])
    cl = result["cross_channel_clues"]
    print("clues addr:", cl["same_address_both_cnt"], "comp:", cl["same_serverCompanyName_both_cnt"],
          "proj:", cl["projectName_overlap_cnt"])
    print("P0 hits CUST-001:", len(p0_hits["CUST-001"]), "CUST-002:", len(p0_hits["CUST-002"]))
    print("unit header:", result["unit_header"]["unit_name_cnt"], "personal:", result["unit_header"]["personal_cnt"],
          "surname:", result["unit_header"]["personal_surname_cnt"])
    print("province empty:", result["region"]["province_empty_cnt"], "city empty:", result["region"]["city_empty_cnt"])
    print("repurchase contacts:", result["repurchase_contact_level"]["repurchase_contact_cnt"])
    print("reconcile:", result["reconcile"])
    print("written:", out)

if __name__ == "__main__":
    main()
