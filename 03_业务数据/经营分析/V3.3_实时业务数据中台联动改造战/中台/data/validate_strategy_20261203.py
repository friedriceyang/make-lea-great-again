# -*- coding: utf-8 -*-
"""
05杨炒锅·数据台账专员 — 最终策略复盘台账独立校验脚本。
只读 customer_strategy_20261203.json 与底册/研究底稿; 不写 ops.db, 不联网。
"""
import json, os, re, sys, collections, sqlite3

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

def _load(fn):
    with open(os.path.join(BASE, fn), encoding="utf-8") as f:
        return json.load(f)

roster = _load("customer_roster_20261203.json")["customers"]
research = _load("customer_research_20261203.json")["research"]
final = _load("customer_strategy_20261203.json")
customers = final["customers"]

roster_by = {c["name"]: c for c in roster}
roster_names = [c["name"] for c in roster]
errors, checks = [], []

def check(cond, msg):
    checks.append((bool(cond), msg))
    if not cond:
        errors.append(msg)

# 1 覆盖度
check(len(customers) == 96, f"户数=96 (实际 {len(customers)})")
check(set(customers) == set(roster_names), "与底册逐名一致, 无缺户/多余户")

groups = collections.defaultdict(list)
for c in roster:
    groups[c["roster_status"]].append(c["name"])

VALID_EVID = {"事实", "推断", "待核实"}
STRAT_FIELDS = ["track", "entry", "next", "basis", "evidence"]
REVIEW_FIELDS = ["stability", "repurchase", "risk", "advice", "basis", "evidence"]

grade_dist, track_dist, sev_dist, rev_dist = (collections.Counter() for _ in range(4))

for name, rec in customers.items():
    r = roster_by[name]
    expect = r["tier"] if r["roster_status"] == "已有台账" else "待评定"
    check(rec["grade"] == expect, f"{name} 分级={rec['grade']} 预期={expect}")
    check(rec["name"] == name, f"{name} name 字段一致")
    for f in STRAT_FIELDS:
        check(str(rec["strategy"].get(f, "")).strip() != "", f"{name}.strategy.{f} 非空")
    for f in REVIEW_FIELDS:
        check(str(rec["review"].get(f, "")).strip() != "", f"{name}.review.{f} 非空")
    for tag, ev in (("strategy", rec["strategy"]["evidence"]), ("review", rec["review"]["evidence"])):
        parts = [p.strip() for p in ev.split("/") if p.strip()]
        check(bool(parts) and all(p in VALID_EVID for p in parts), f"{name}.{tag}.evidence 合法={ev}")
    if r["roster_status"] == "名单新增·暂无成交":
        check(rec["review"]["evidence"] == "待核实", f"{name} 空态 evidence=待核实")
    grade_dist[rec["grade"]] += 1
    track_dist[rec["strategy"]["track"]] += 1
    sev_dist[rec["strategy"]["evidence"]] += 1
    rev_dist[rec["review"]["evidence"]] += 1

# 分级分布核验
check(sum(grade_dist[k] for k in ("A", "B", "C", "D")) == 77, "台账户 77")
check(grade_dist["待评定"] == 19, "待评定 19 (薄样本3+空态16)")

# 近似主体
check("珠海奕源材料技术有限公司" in customers and "珠海奕源科技有限公司" in customers, "近似主体两条记录并存")
check(customers["珠海奕源材料技术有限公司"]["grade"] == "待评定", "材料技术(空态)未并入台账主体")

# 合规扫描
PHONE_RE = re.compile(r"1[3-9]\d{9}")
WORDS = ["联系人", "联系电话", "报价", "折扣", "下浮", "供货承诺", "交期承诺", "竞品"]
hits = []
for name, rec in customers.items():
    blob = json.dumps(rec, ensure_ascii=False)
    ph = PHONE_RE.search(blob)
    if ph:
        hits.append((name, "手机号", ph.group()))
    for w in WORDS:
        if w in blob:
            hits.append((name, "敏感词", w))
check(not hits, f"合规扫描 0 命中 (实际 {len(hits)})")

# 口径违禁
FORBIDDEN = ["同比增长", "同比下降", "合计成交", "两口径相加", "相加求和", "毛利", "利润率"]
caliber = []
for name, rec in customers.items():
    blob = json.dumps(rec, ensure_ascii=False)
    for w in FORBIDDEN:
        if w in blob:
            caliber.append((name, w))
check(not caliber, f"口径违禁措辞 0 命中 (实际 {len(caliber)})")

# open_items 与研究底稿差额户一致性
ratio_re = re.compile(r"相差\s*([0-9]+(?:\.[0-9]+)?)\s*倍")
flagged = [n for n in roster_names if ratio_re.search(research.get(n, {}).get("tier_check", "") or "")]
oi = final["meta"].get("open_items", [])
check(len(oi) == len(flagged), f"open_items {len(oi)} 户 = 研究底稿差额标注 {len(flagged)} 户")
oi_names = [x["name"] for x in oi]
check(set(oi_names) == set(flagged), "open_items 名单与研究底稿差额标注一致")

# 只读 ops.db 抽查 (不写库)
db_path = os.path.join(BASE, "ops.db")
db_note = "未连接"
try:
    uri = f"file:{db_path}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    cur = con.execute("SELECT COUNT(*) FROM customers")
    db_cnt = cur.fetchone()[0]
    con.close()
    db_note = f"只读抽查 customers 表 {db_cnt} 户 (台账 77 口径以底册为准)"
    check(db_cnt == 77, f"ops.db customers={db_cnt} 与台账 77 一致")
except Exception as e:
    db_note = f"只读抽查跳过: {e}"

print("=== 独立校验结果 ===")
print(db_note)
print("分级分布:", dict(grade_dist))
print("track 分布:", dict(track_dist))
print("策略证据态:", dict(sev_dist))
print("复盘证据态:", dict(rev_dist))
print("open_items:", len(oi))
print("合规命中:", len(hits))
print("校验项:", len(checks), "失败:", len(errors))
for e in errors:
    print("  ERR:", e)

# 落盘校验结果
result = {
    "db_note": db_note,
    "grade_dist": dict(grade_dist),
    "track_dist": dict(track_dist),
    "strat_evid_dist": dict(sev_dist),
    "review_evid_dist": dict(rev_dist),
    "open_items": oi,
    "compliance_hits": hits,
    "errors": errors,
    "checks_total": len(checks),
    "checks_failed": len(errors),
}
with open(os.path.join(BASE, "_validate_summary_20261203.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

sys.exit(1 if errors else 0)
