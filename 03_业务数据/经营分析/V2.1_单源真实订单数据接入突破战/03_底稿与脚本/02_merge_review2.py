# -*- coding: utf-8 -*-
"""第二轮深挖：异常键、掩码号、P0 精确地址线索、地区解析质量、跨渠道电话/姓名重叠。"""
import csv, json, os, re, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
SCR = os.path.join(BASE, "03_底稿与脚本")
TBL = os.path.join(BASE, "02_迁入数据表")

def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

snap = json.load(open(os.path.join(SCR, "contact_raw_snapshot.json"), encoding="utf-8"))
cust_rows = {r["cust_id"]: r for r in load_csv(os.path.join(TBL, "dim_customer.csv"))}
orders = load_csv(os.path.join(TBL, "fact_order.csv"))
ord_by = collections.defaultdict(list)
for o in orders:
    ord_by[o["cust_id"]].append(o)

MASK = re.compile(r"\*")
DIGIT = re.compile(r"^\d+$")
GENERIC = {"先生", "女士", "同志", "老师", "小姐", "经理", "老板"}
# 单位抬头后缀（严格，避免把“连/营/排”等人名误判）
UNIT_SUFFIX = re.compile(r"(公司|有限责任|集团|局|学院|医院|中心|大队|武装部|热力|物业|委员会|政府|学校|银行|派出所|中队|支队|园区|管理处|研究院|研究所|部队|某部|服务站|经营部|商店|经销处|宾馆|招待所|指挥部|分厂|工厂)$")
UNIT_ANY = re.compile(r"公司|局|学院|医院|中心|大队|武装部|热力|物业|委员会|政府|学校|银行|派出所|中队|支队|园区|管理处|研究院|研究所|部队|某部|服务站|经营部|商店|经销处|宾馆|招待所|指挥部")

diag = {"masked_phone": [], "anomaly_name": [], "unit_name_contacts": [],
        "address_unit_clue": [], "person_with_remark": [], "cross_phone": [],
        "cross_name_only": [], "p0_exact_addr": [], "city_anomaly": [], "province_dist": {}}

prov_dist = collections.Counter()
for cid, row in cust_rows.items():
    prov_dist[row["province"]] += 1
    city = row["city"]
    if city.startswith("省") or city in ("",) and row["province"]:
        diag["city_anomaly"].append({"cust_id": cid, "province": row["province"], "city": city, "name": row["cust_name"]})
diag["province_dist"] = dict(prov_dist.most_common())

phone_by_ch = {"JW": {}, "JD": {}}
name_by_ch = {"JW": {}, "JD": {}}
for cid, recs in snap.items():
    r = recs[0]
    ch = r["channel"]
    name = (r["name"] or "").strip()
    ph = (r["phone"] or "").strip()
    phone_by_ch[ch].setdefault(ph, set()).add(cid)
    name_by_ch[ch].setdefault(name, set()).add(cid)
    rec = {"cust_id": cid, "channel": ch, "name": name, "phone": ph,
           "address": (r.get("address") or "").strip(),
           "serverCompanyName": (r.get("serverCompanyName") or "").strip(),
           "projectName": (r.get("projectName") or "").strip(),
           "order_cnt": len(ord_by[cid])}
    if MASK.search(ph):
        diag["masked_phone"].append(rec)
    # 姓名异常
    if not name or name in GENERIC or DIGIT.match(name) or len(name) == 1:
        diag["anomaly_name"].append({**rec, "issue": "空/泛称/纯数字/单字"})
    elif re.search(r"[0-9]{2,}", name) or "（" in name or "(" in name or " " in name:
        diag["person_with_remark"].append(rec)
    # 单位抬头判定
    if UNIT_ANY.search(name) or UNIT_SUFFIX.search(name):
        diag["unit_name_contacts"].append(rec)
    elif UNIT_ANY.search(rec["address"]):
        diag["address_unit_clue"].append(rec)

# 跨渠道：电话交集（同名才合规并码；电话同姓名不同仅线索）
jw_ph, jd_ph = set(phone_by_ch["JW"]), set(phone_by_ch["JD"])
for ph in sorted(jw_ph & jd_ph):
    jw_n = {(n, c) for n, cs in name_by_ch["JW"].items() if ph in phone_by_ch["JW"].get(ph, set()) for c in cs}
    jd_n = {(n, c) for n, cs in name_by_ch["JD"].items() if ph in phone_by_ch["JD"].get(ph, set()) for c in cs}
    jw_names = {x[0] for x in jw_n}; jd_names = {x[0] for x in jd_n}
    diag["cross_phone"].append({"phone": ph, "jw": sorted(jw_n)[:5], "jd": sorted(jd_n)[:5],
                                "name_equal": jw_names == jd_names})
# 跨渠道姓名交集（电话不同，仅线索）
jw_nm, jd_nm = set(name_by_ch["JW"]), set(name_by_ch["JD"])
for nm in sorted(jw_nm & jd_nm):
    diag["cross_name_only"].append({"name": nm, "jw": sorted(name_by_ch["JW"][nm]), "jd": sorted(name_by_ch["JD"][nm])})

# P0 精确地址/单位扫描
for cid, recs in snap.items():
    blob = " ".join((r.get("address") or "") + " " + (r.get("name") or "") for r in recs)
    if "玉兰路" in blob or ("宁波" in blob and ("高新" in blob or "公安" in blob or "分局" in blob)):
        diag["p0_exact_addr"].append({"cust_id": cid, "channel": recs[0]["channel"],
                                      "name": recs[0]["name"], "address": recs[0]["address"]})
    if "自然资源部" in blob:
        diag["p0_exact_addr"].append({"cust_id": cid, "channel": recs[0]["channel"],
                                      "name": recs[0]["name"], "address": recs[0]["address"], "note": "自然资源部字样"})

out = os.path.join(SCR, "02_merge_review2_result.json")
json.dump(diag, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("masked phone contacts:", len(diag["masked_phone"]))
print("anomaly name:", len(diag["anomaly_name"]))
print("person_with_remark:", len(diag["person_with_remark"]))
print("unit_name_contacts:", len(diag["unit_name_contacts"]))
print("address_unit_clue:", len(diag["address_unit_clue"]))
print("cross phone overlap:", len(diag["cross_phone"]), "name_equal:", sum(1 for x in diag["cross_phone"] if x["name_equal"]))
print("cross name-only overlap:", len(diag["cross_name_only"]))
print("p0 exact/near:", len(diag["p0_exact_addr"]))
print("city anomaly:", len(diag["city_anomaly"]))
print("province dist:", diag["province_dist"])
