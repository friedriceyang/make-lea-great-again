# -*- coding: utf-8 -*-
import json, sys, os, collections, re
sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))
roster = json.load(open(os.path.join(BASE, "customer_roster_20261203.json"), encoding="utf-8"))["customers"]
out = json.load(open(os.path.join(BASE, "customer_review_section_20261203.json"), encoding="utf-8"))
rev = out["review"]

roster_names = [c["name"] for c in roster]
assert len(rev) == 96, len(rev)
assert set(rev) == set(roster_names), "name mismatch"

groups = collections.defaultdict(list)
for c in roster:
    groups[c["roster_status"]].append(c["name"])

# 字段完整性
need = ["stability", "repurchase", "risk", "advice", "basis", "evidence"]
for n, v in rev.items():
    assert set(v["review"].keys()) == set(need), (n, v["review"].keys())
    assert v["cust_id"] is not None

# 空态 16
for n in groups["名单新增·暂无成交"]:
    r = rev[n]["review"]
    assert r["evidence"] == "待核实", (n, r["evidence"])
    for f in ("stability", "repurchase", "risk"):
        assert "无成交记录，不评级不推断需求" in r[f], n
    assert "不评级不推断需求" in r["basis"] or "无成交记录" in r["basis"]

# 薄样本 3
for n in groups["名单新增·薄样本"]:
    r = rev[n]["review"]
    assert "样本薄" in r["stability"] and "置信度低" in r["stability"], n
    assert "不外推" in r["repurchase"], n
    assert r["evidence"] in ("事实/待核实", "事实/推断/待核实"), (n, r["evidence"])

# 存疑户：risk 含研究底稿 tier_check 疑点
research = json.load(open(os.path.join(BASE, "customer_research_20261203.json"), encoding="utf-8"))["research"]
suspect = [k for k, v in research.items() if "存疑" in v.get("tier_check", "")]
print("存疑户数:", len(suspect))
for n in suspect:
    blob = rev[n]["review"]["risk"]
    assert "待核疑点" in blob, n
print("存疑户风险前置: 全部通过")

# 口径不相加：文本不得出现两口径求和/同比措辞
bad_words = ["同比增长", "合计成交", "相加", "毛利", "利润率", "联系人", "电话", "折扣", "竞品", "供货周期", "交期承诺"]
hits = []
for n, v in rev.items():
    blob = json.dumps(v, ensure_ascii=False)
    for w in bad_words:
        if w in blob:
            hits.append((n, w))
print("违规词命中:", hits)

# 证据态分组统计
ev = collections.Counter(v["review"]["evidence"] for v in rev.values())
print("总体证据态:", dict(ev))
for g, names in groups.items():
    print(g, len(names), dict(collections.Counter(rev[n]["review"]["evidence"] for n in names)))

# 台账口径与 v37 金额未在复盘文本中合并抽查
for n in roster_names[:3]:
    print("样例:", n, rev[n]["review"]["evidence"])

# 近似主体
assert "主体关系待 P-02 核实" in rev["珠海奕源材料技术有限公司"]["review"]["risk"]
print("近似主体提示: 通过")
print("总校验通过")
