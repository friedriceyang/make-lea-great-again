# -*- coding: utf-8 -*-
import json, os, re, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data"
out = json.load(open(os.path.join(BASE, "customer_research_20261203.json"), encoding="utf-8"))
ros = json.load(open(os.path.join(BASE, "customer_roster_20261203.json"), encoding="utf-8"))
roster = {c["name"]: c for c in ros["customers"]}
R = out["research"]

# 1. 户数与名单一致
assert set(R.keys()) == set(roster.keys()), "名单不一致"
print("总户数:", len(R))

grp = collections.Counter()
doubt = []
errors = []
FORBIDDEN = [r"1[3-9]\d{9}", r"电话", r"联系人", r"折扣", r"报价", r"供货承诺", r"交期承诺"]

for name, rec in R.items():
    r = roster[name]
    grp[r["roster_status"]] += 1
    # 结构字段
    for f in ["cust_id", "roster_status", "tier", "value_basis", "tier_check", "weak_signals", "data_gaps", "evidence"]:
        if f not in rec:
            errors.append((name, "缺字段 " + f))
    if rec["cust_id"] != (r.get("cust_id") or ""):
        errors.append((name, "cust_id 不一致"))
    if rec["roster_status"] != r["roster_status"]:
        errors.append((name, "roster_status 不一致"))
    if rec["tier"] != (r.get("tier") or ""):
        errors.append((name, "tier 被改动"))
    # 分组规则
    if r["roster_status"] == "名单新增·暂无成交":
        if rec["value_basis"] != "暂无成交记录，无价值定级依据":
            errors.append((name, "空态 basis 文案不符"))
        if rec["evidence"] != "待核实":
            errors.append((name, "空态 evidence 应为待核实"))
        if rec["weak_signals"]:
            errors.append((name, "空态 weak_signals 应为空"))
    if r["roster_status"] == "名单新增·薄样本":
        if "置信度低" not in rec["value_basis"]:
            errors.append((name, "薄样本缺置信度标注"))
    if rec["tier_check"].startswith("存疑"):
        doubt.append(name)
    # 禁用词扫描
    blob = json.dumps(rec, ensure_ascii=False)
    for pat in FORBIDDEN:
        if re.search(pat, blob):
            errors.append((name, "命中禁用词 " + pat))

print("分组:", dict(grp))
print("存疑户数:", len(doubt))
print("存疑名单:", doubt)
print("错误数:", len(errors))
for e in errors:
    print(e)

# 抽样展示
for n in ["陵水广纳达实业有限公司", "辽宁雪辰科技有限公司", "沈阳牧泽贸易有限公司",
          "信创装备科技(辽宁)有限公司", "珠海奕源材料技术有限公司", "珠海奕源科技有限公司"]:
    print("\n====", n)
    print(json.dumps(R[n], ensure_ascii=False, indent=1))
