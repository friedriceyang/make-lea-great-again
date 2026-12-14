# -*- coding: utf-8 -*-
"""
05杨炒锅·数据台账专员 — 20261203 策略/复盘分册勾稽合并脚本。
输入:
  customer_roster_20261203.json          (底册 96 户)
  customer_research_20261203.json        (研究底稿)
  customer_strategy_section_20261203.json (03 策略分册)
  customer_review_section_20261203.json  (06 复盘分册)
输出:
  customer_strategy_20261203.json        (最终策略复盘台账, 按 name 索引)
约束: 不重复建卡、不造无证据记录、不写 ops.db、不联网; 台账口径与 v37 去重整单口径不相加、不互算同比。
"""
import json, os, re, sys, collections

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

def _load(fn):
    with open(os.path.join(BASE, fn), encoding="utf-8") as f:
        return json.load(f)

roster_doc = _load("customer_roster_20261203.json")
research_doc = _load("customer_research_20261203.json")
strategy_doc = _load("customer_strategy_section_20261203.json")
review_doc = _load("customer_review_section_20261203.json")

roster = roster_doc["customers"]
research = research_doc["research"]
strategy = strategy_doc["strategy"]
review = review_doc["review"]

roster_names = [c["name"] for c in roster]
roster_by = {c["name"]: c for c in roster}

errors = []          # 硬性错误
warnings = []        # 提示/待核

# ---------- 规则 1: 覆盖度 ----------
strat_names = list(strategy.keys())
rev_names = list(review.keys())
if len(roster_names) != 96:
    errors.append(f"底册户数={len(roster_names)}, 应为 96")
if set(strat_names) != set(roster_names):
    missing = [n for n in roster_names if n not in strategy]
    extra = [n for n in strat_names if n not in roster_by]
    if missing: errors.append(f"策略分册缺户: {missing}")
    if extra: errors.append(f"策略分册多余户: {extra}")
if set(rev_names) != set(roster_names):
    missing = [n for n in roster_names if n not in review]
    extra = [n for n in rev_names if n not in roster_by]
    if missing: errors.append(f"复盘分册缺户: {missing}")
    if extra: errors.append(f"复盘分册多余户: {extra}")

# 分组
groups = collections.defaultdict(list)
for c in roster:
    groups[c["roster_status"]].append(c["name"])
DB_GROUP = "已有台账"
THIN_GROUP = "名单新增·薄样本"
EMPTY_GROUP = "名单新增·暂无成交"

VALID_EVID = {"事实", "推断", "待核实"}
STRAT_FIELDS = ["track", "entry", "next", "basis", "evidence"]
REVIEW_FIELDS = ["stability", "repurchase", "risk", "advice", "basis", "evidence"]

# ---------- 规则 2/3: 分级 + 字段完整 + 证据态 ----------
def evidence_ok(ev):
    parts = [p.strip() for p in ev.split("/") if p.strip()]
    return bool(parts) and all(p in VALID_EVID for p in parts)

merged = {}
grade_dist = collections.Counter()
track_dist = collections.Counter()
strat_evid_dist = collections.Counter()
review_evid_dist = collections.Counter()

for name in roster_names:
    r = roster_by[name]
    s = strategy.get(name, {})
    rv = review.get(name, {})
    sr = s.get("strategy", {})
    rr = rv.get("review", {})

    # 分级预期
    if r["roster_status"] == DB_GROUP:
        expect_grade = r["tier"]
    else:
        expect_grade = "待评定"
    grade = s.get("grade", "")
    if grade != expect_grade:
        errors.append(f"分级不一致: {name} 分册grade={grade} 底册预期={expect_grade}")

    # 字段完整
    for f in STRAT_FIELDS:
        if f not in sr or not str(sr.get(f, "")).strip():
            errors.append(f"策略字段缺失/为空: {name}.strategy.{f}")
    for f in REVIEW_FIELDS:
        if f not in rr or not str(rr.get(f, "")).strip():
            errors.append(f"复盘字段缺失/为空: {name}.review.{f}")

    # 证据态
    se = sr.get("evidence", "")
    re_ = rr.get("evidence", "")
    if not evidence_ok(se):
        errors.append(f"策略证据态非法: {name} evidence={se!r}")
    if not evidence_ok(re_):
        errors.append(f"复盘证据态非法: {name} evidence={re_!r}")
    if r["roster_status"] == EMPTY_GROUP and re_ != "待核实":
        errors.append(f"空态复盘证据态应为待核实: {name} evidence={re_!r}")

    cust_id = s.get("cust_id", "") or rv.get("cust_id", "") or r.get("cust_id", "") or ""

    merged[name] = {
        "name": name,
        "cust_id": cust_id,
        "grade": grade,
        "strategy": {k: sr.get(k, "") for k in STRAT_FIELDS},
        "review": {k: rr.get(k, "") for k in REVIEW_FIELDS},
    }
    grade_dist[grade] += 1
    track_dist[sr.get("track", "")] += 1
    strat_evid_dist[se] += 1
    review_evid_dist[re_] += 1

# ---------- 规则 6: 口径差额挂账 (open_items) ----------
# 02 研究底稿 tier_check 标注「相差 X 倍, 两套口径状态/退款过滤规则待 05 炒锅复核」的户。
ratio_re = re.compile(r"相差\s*([0-9]+(?:\.[0-9]+)?)\s*倍")
open_items = []
for name in roster_names:
    r = roster_by[name]
    rz = research.get(name, {})
    tc = rz.get("tier_check", "") or ""
    m = ratio_re.search(tc)
    if not m:
        continue
    am = r.get("amt_wan")
    v37 = (r.get("v37") or {}).get("amt_wan")
    am = float(am) if am is not None else 0.0
    v37 = float(v37) if v37 is not None else 0.0
    if am > 0 and v37 > 0:
        ratio = round(max(am, v37) / min(am, v37), 2)
    else:
        ratio = None  # 一侧为 0, 不可比, 不取平均/不取舍
    # 待核事项: 保留研究底稿原文, 不二次改写数字
    pending = tc.strip()
    open_items.append({
        "name": name,
        "roster_amt_wan": am,
        "v37_amt_wan": v37,
        "ratio_multiple": ratio,
        "pending": pending,
        "note": "台账口径与 v37 去重整单口径分别列示, 不相加、不互算同比; 状态/退款过滤规则待核; 不取平均、不取舍、不合并。",
    })

# ---------- 规则 7: 近似主体保持两条 ----------
for n in ["珠海奕源材料技术有限公司", "珠海奕源科技有限公司"]:
    if n not in merged:
        errors.append(f"近似主体记录缺失: {n}")
if "珠海奕源材料技术有限公司" in merged and "珠海奕源科技有限公司" in merged:
    if merged["珠海奕源材料技术有限公司"]["grade"] != "待评定":
        errors.append("珠海奕源材料技术有限公司(空态)应保持待评定, 不与台账主体合并")

# ---------- 规则 5: 合规扫描 (合并全文) ----------
PHONE_RE = re.compile(r"1[3-9]\d{9}")
COMPLIANCE_WORDS = ["联系人", "联系电话", "报价", "折扣", "下浮", "供货承诺", "交期承诺", "竞品"]
compliance_hits = []
for name, rec in merged.items():
    blob = json.dumps(rec, ensure_ascii=False)
    ph = PHONE_RE.search(blob)
    if ph:
        compliance_hits.append({"customer": name, "type": "手机号", "match": ph.group()})
    for w in COMPLIANCE_WORDS:
        if w in blob:
            compliance_hits.append({"customer": name, "type": "敏感词", "match": w})

# ---------- 规则 4: 口径合并检查 (文本不得出现两口径求和/同比措辞) ----------
FORBIDDEN = ["同比增长", "同比下降", "合计成交", "两口径相加", "相加求和", "毛利", "利润率"]
caliber_hits = []
for name, rec in merged.items():
    blob = json.dumps(rec, ensure_ascii=False)
    for w in FORBIDDEN:
        if w in blob:
            caliber_hits.append({"customer": name, "match": w})

# ---------- 写出最终 JSON ----------
out = {
    "meta": {
        "generated_at": "2026-12-03",
        "owner": "杨帆",
        "total": len(merged),
        "sources": [
            "customer_roster_20261203.json",
            "customer_research_20261203.json",
            "customer_strategy_section_20261203.json",
            "customer_review_section_20261203.json",
        ],
        "note": "台账口径/v37去重整单口径并列不相加；内部准备稿，未授权不外联不报价；未写 ops.db",
        "open_items": open_items,
    },
    "customers": merged,
}

out_path = os.path.join(BASE, "customer_strategy_20261203.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# ---------- 汇总打印 ----------
print("=== 合并完成 ===")
print("输出:", out_path)
print("覆盖户数:", len(merged), "/ 96")
print("分级分布:", dict(grade_dist))
print("track 分布:", dict(track_dist))
print("策略证据态:", dict(strat_evid_dist))
print("复盘证据态:", dict(review_evid_dist))
print("open_items 户数:", len(open_items))
for oi in open_items:
    print(f"  - {oi['name']} 台账={oi['roster_amt_wan']} v37={oi['v37_amt_wan']} 倍数={oi['ratio_multiple']}")
print("合规命中:", len(compliance_hits))
for h in compliance_hits:
    print("  ", h)
print("口径违禁措辞:", len(caliber_hits))
for h in caliber_hits:
    print("  ", h)
print("硬性错误:", len(errors))
for e in errors:
    print("  ERR:", e)
print("提示/待核:", len(warnings))
for w in warnings:
    print("  WARN:", w)

# 错误落盘供校验脚本读取
summary = {
    "errors": errors,
    "warnings": warnings,
    "grade_dist": dict(grade_dist),
    "track_dist": dict(track_dist),
    "strat_evid_dist": dict(strat_evid_dist),
    "review_evid_dist": dict(review_evid_dist),
    "open_items": open_items,
    "compliance_hits": compliance_hits,
    "caliber_hits": caliber_hits,
}
with open(os.path.join(BASE, "_merge_summary_20261203.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)

if errors:
    sys.exit(1)
