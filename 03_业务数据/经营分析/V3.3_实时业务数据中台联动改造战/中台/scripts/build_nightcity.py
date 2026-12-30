#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把中台真实数据（只读 ops.db + 现有 snapshot.json）转换为 nightcity-os 数据契约的
snapshot.json / fy.json，再调用 build.py 注入单文件看板。
口径纪律：
- 只读数据库，不写业务表；成本/毛利/库存保持空态；不展示标讯联系人/电话。
- 净额=正向+红冲；红冲金额不在页面单独上图（数据层保留 negative 仅用于计算净额）；未覆盖月份不填 0、不造客户。
- 两套口径（v37 去重整单 / orders 交易明细 / backend 后台实取）并列，不相加。
"""
import json, os, re, glob, sqlite3, subprocess, sys
from pathlib import Path
from collections import Counter, defaultdict

# 中台根：优先环境变量 MLGA_ROOT（换机器/多副本时用），否则从本文件位置推导（中台整体搬迁即可用）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'ops.db')
SNAP = os.path.join(ROOT, 'data', 'snapshot.json')
NC = os.path.join(ROOT, 'nightcity')
DATA = os.path.join(NC, 'data')
os.makedirs(DATA, exist_ok=True)

snap = json.load(open(SNAP, encoding='utf-8'))


def _latest_ledger(prefix, fallback, exclude=('draft', 'section')):
    """自动取 data 目录下最新 prefix_YYYYMMDD.json（排除 draft / section）；无新版回退兜底。"""
    fs = [f for f in glob.glob(os.path.join(ROOT, 'data', prefix + '_*.json'))
          if not any(x in os.path.basename(f) for x in exclude)]
    fs.sort()
    return fs[-1] if fs else fallback


# 策略稿 / 客户底册：跟随日期滚动（2026-12-14 修）
# 原来硬编码 customer_strategy_20261203.json，导致 03 当天补的策略稿只落 action_cards 表，
# 看板策略页仍读 12-03 旧文件 —— 写了等于没上屏。现与采集清单同口径滚动。
STRAT = _latest_ledger('customer_strategy', os.path.join(ROOT, 'data', 'customer_strategy_20261203.json'))
ROSTER = _latest_ledger('customer_roster', os.path.join(ROOT, 'data', 'customer_roster_20261203.json'))
strategy = json.load(open(STRAT, encoding='utf-8'))
strat_by_name = {n: v for n, v in strategy.get('customers', {}).items()}
roster_doc = json.load(open(ROSTER, encoding='utf-8'))
roster_by_name = {x['name']: x for x in roster_doc.get('customers', [])}

# 商机采集清单 + 客户匹配台账（只读 JSON，不入库、不回写 ops.db）；随每日刷新自动滚动
COLLECT = _latest_ledger('inquiry_collect', os.path.join(ROOT, 'data', 'inquiry_collect_20261203.json'))
MATCHDOC = _latest_ledger('cust_inq_match', os.path.join(ROOT, 'data', 'cust_inq_match_20261203.json'))
collect = json.load(open(COLLECT, encoding='utf-8'))
matchdoc = json.load(open(MATCHDOC, encoding='utf-8'))

# 淘汰/无法核验名单（01 逐条核源结论）：不进有效标讯口径，避免页面数 > 台账数
_EXCL_DOC = _latest_ledger('inquiry_excluded', '')
_EXCL = {}
if _EXCL_DOC:
    try:
        _EXCL = {x['inq_id']: x.get('reason') or '' for x
                 in json.load(open(_EXCL_DOC, encoding='utf-8')).get('excluded', [])}
    except Exception:
        _EXCL = {}
con = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True)
con.row_factory = sqlite3.Row

# 策略 / 复盘对象字段归一：缺项给空串，不写联系人/电话，不改业务表
STRAT_KEYS = ('track', 'entry', 'next', 'basis', 'evidence')
REV_KEYS = ('stability', 'repurchase', 'risk', 'advice', 'basis', 'evidence')

def _pack_strat(rec):
    rec = rec or {}
    s = rec.get('strategy', {}) or {}
    r = rec.get('review', {}) or {}
    return ({k: (s.get(k) or '') for k in STRAT_KEYS},
            {k: (r.get(k) or '') for k in REV_KEYS})

# ---------- 只读取数：orders 负金额（红冲）按月、品类笔数 ----------
neg_by_period = defaultdict(lambda: {"amt": 0.0, "rows": 0})
cat_cnt = Counter()
for r in con.execute("SELECT period, product_l1, amt FROM orders"):
    p = r["period"] or "未知"
    if r["amt"] is not None and r["amt"] < 0:
        neg_by_period[p]["amt"] += r["amt"]
        neg_by_period[p]["rows"] += 1
    cat_cnt[r["product_l1"] or "未知"] += 1

# v37_orders 按 客户+月 取首末日期（去重 order_code）
first_last = {}
seen = set()
for r in con.execute("SELECT order_code, customer_name, period, order_date FROM v37_orders"):
    oc = r["order_code"]
    if oc in seen:
        continue
    seen.add(oc)
    name = r["customer_name"] or "未署名客户"
    p = r["period"] or "未知"
    d = r["order_date"] or ""
    k = (name, p)
    if k not in first_last:
        first_last[k] = [d, d]
    else:
        if d and d < first_last[k][0]:
            first_last[k][0] = d
        if d and d > first_last[k][1]:
            first_last[k][1] = d
# 客户集中度（v37 去重整单口径：先按 order_code 去重，再按客户名聚合，仅有名客户）
_tot_dedup = con.execute("""SELECT ROUND(SUM(amt),2) FROM (
    SELECT order_code, amount amt,
           ROW_NUMBER() OVER (PARTITION BY order_code ORDER BY order_date) rn
    FROM v37_orders) WHERE rn=1""").fetchone()[0] or 0
ranked = [r[1] for r in con.execute("""SELECT customer_name, SUM(amt) a FROM (
    SELECT order_code, customer_name, amount amt,
           ROW_NUMBER() OVER (PARTITION BY order_code ORDER BY order_date) rn
    FROM v37_orders) WHERE rn=1 AND customer_name IS NOT NULL AND TRIM(customer_name)<>''
    GROUP BY customer_name ORDER BY a DESC""")]
concentration = {
    "named": len(ranked),
    "total_amt": round(_tot_dedup, 2),
    "top5_pct": round(sum(ranked[:5]) / _tot_dedup * 100, 1) if _tot_dedup else 0,
}

# ---------- 主营品类：统计 / 方向映射 / 月度趋势（品类粒度；无 SKU/品牌/价格/库存来源） ----------
cat_stats = [{
    "l1": r["l1"], "l2": r["l2"],
    "amt": round(r["amt"] or 0, 2),
    "order_cnt": r["order_cnt"] or 0, "cust_cnt": r["cust_cnt"] or 0,
    "repeat_cust_cnt": r["repeat_cust_cnt"] or 0,
    "amt_share": round((r["amt_share"] or 0) * 100, 1),
    "order_share": round((r["order_share"] or 0) * 100, 1),
    "cust_coverage": round((r["cust_coverage"] or 0) * 100, 1),
    "completeness": r["completeness"] or "", "caliber": r["caliber"] or "",
} for r in con.execute("SELECT * FROM product_stats ORDER BY amt DESC")]
cat_dict = [{
    "l1": r["l1"], "l2": r["l2"],
    "biz": r["biz_direction"] or "", "basis": r["mapping_basis"] or "",
    "conf": r["confidence"] or "", "note": r["note"] or "",
} for r in con.execute("SELECT * FROM category_dict")]
cat_month = [{
    "period": r["period"], "l1": r["l1"], "l2": r["l2"],
    "amt": round(r["amt"] or 0, 2), "order_cnt": r["order_cnt"] or 0,
} for r in con.execute("SELECT * FROM category_month ORDER BY period, amt DESC")]
_dict_by_key = {(d["l1"], d["l2"]): d for d in cat_dict}
for s in cat_stats:
    d = _dict_by_key.get((s["l1"], s["l2"]), {})
    s["biz"] = d.get("biz", "")
    s["conf"] = d.get("conf", "")

con.close()

# ---------- 客户：分层 / 省份 / 档案六板块字段（台账口径，待主体核验） ----------
prof_by_id = {p["cust_id"]: p for p in snap["customer_profile"]}
struct_by_id = {x["cust_id"]: x for x in snap["customer_structure"]}
cust = []
tier = Counter()
known_names = set()
for c in snap["customers"]:
    known_names.add(c["name"])
    t = c["tier"] or "D"
    rec = strat_by_name.get(c["name"])
    grade = (rec or {}).get("grade") or t
    tier[grade] += 1
    prof = prof_by_id.get(c["cust_id"], {})
    st = struct_by_id.get(c["cust_id"], {})
    strat, rev = _pack_strat(rec)
    rost = roster_by_name.get(c["name"], {})
    cust.append({
        "n": c["name"],
        "t": grade,
        "a": round(c["amt_wan"] or 0, 2),
        "o": c["orders"] or 0,
        "p": prof.get("province") or "未知",
        "r": c["risk_level"] or "低",
        # 画像
        "city": prof.get("city") or "",
        "ind": prof.get("industry") or "",
        "kw": prof.get("keywords") or "",
        "ev": prof.get("evidence_level") or "",
        "vs": prof.get("verify_status") or "",
        # 历史业绩 / 复购
        "m": c.get("months") or 0,
        "rp": c.get("repurchase") or 0,
        "ld": c.get("last_date") or "",
        "ctg": c.get("categories") or 0,
        # 采购偏好 / 结构
        "mp": c.get("main_products") or "",
        "t1": st.get("top_l1") or "",
        "t2": st.get("top_l2") or "",
        "rl2": st.get("repeat_l2") or "",
        "cb": st.get("combo") or "",
        "st": st.get("struct_type") or "",
        "ec": st.get("expand_candidate") or "",
        # 风险标签
        "rt": c.get("risk_tags") or "",
        # 底册状态 / 策略 / 复盘（只读研究产物，不回写业务表）
        "rs": rost.get("roster_status") or "已有台账",
        "strat": strat,
        "rev": rev,
    })

# ---------- 19 户非台账（3 薄样本 + 16 空态）：按底册补齐，grade=待评定 ----------
for name, rost in roster_by_name.items():
    if rost.get("in_db") or name in known_names:
        continue
    rec = strat_by_name.get(name)
    grade = (rec or {}).get("grade") or "待评定"
    tier[grade] += 1
    v37 = rost.get("v37") or {}
    strat, rev = _pack_strat(rec)
    cust.append({
        "n": name,
        "t": grade,
        "a": round(rost.get("amt_wan") or 0, 2),
        "o": rost.get("orders") or 0,
        "p": rost.get("province") or "",
        "r": rost.get("risk_level") or "",
        "city": rost.get("city") or "",
        "ind": rost.get("industry") or "",
        "kw": rost.get("keywords") or "",
        "ev": rost.get("evidence_level") or "",
        "vs": rost.get("verify_status") or "",
        "m": rost.get("months") or 0,
        "rp": rost.get("repurchase") or 0,
        "ld": v37.get("last_date") or "",
        "ctg": rost.get("categories") or 0,
        "mp": rost.get("main_products") or "",
        "t1": rost.get("top_l1") or "",
        "t2": rost.get("top_l2") or "",
        "rl2": rost.get("repeat_l2") or "",
        "cb": rost.get("combo") or "",
        "st": rost.get("struct_type") or "",
        "ec": rost.get("expand_candidate") or "",
        "rt": rost.get("risk_tags") or "",
        "rs": rost.get("roster_status") or "",
        "strat": strat,
        "rev": rev,
    })

# ---------- FY 成交客户地域兜底：台账已核验优先，名称地名推断兜底（待主体核验） ----------
def _norm_name(x):
    return re.sub(r"\s+", "", (x or "").replace("（", "(").replace("）", ")"))

CITY2PROV = {
    # 黑龙江
    "哈尔滨": "黑龙江", "齐齐哈尔": "黑龙江", "牡丹江": "黑龙江", "佳木斯": "黑龙江",
    "大庆": "黑龙江", "绥化": "黑龙江",
    # 吉林
    "长春": "吉林", "通化": "吉林", "吉林市": "吉林",
    # 辽宁
    "沈阳": "辽宁", "大连": "辽宁", "鞍山": "辽宁",
    # 江苏
    "南京": "江苏", "南通": "江苏", "连云港": "江苏",
    # 湖北 / 四川 / 山东
    "武汉": "湖北", "成都": "四川", "宜宾": "四川",
    "济南": "山东", "青岛": "山东", "烟台": "山东",
}
PROV2PROV = {
    "黑龙江": "黑龙江", "吉林": "吉林", "辽宁": "辽宁", "江苏": "江苏", "湖北": "湖北",
    "四川": "四川", "山东": "山东", "海南": "海南", "云南": "云南", "甘肃": "甘肃",
    "广东": "广东", "广西": "广西", "浙江": "浙江", "河南": "河南", "河北": "河北",
    "湖南": "湖南", "福建": "福建", "安徽": "安徽", "山西": "山西",
}
# 非外部客户 / 无主体：强制不映射到外部省份（内部主体类型待 P-02 核验）
GEO_EXCLUDE = {"未署名客户", "天章长春分公司", "天章沈阳分公司", "哈市分公司经理"}
# 2026-12-23 杨帆人工核定：以下对象先不计省份，归入“未分类”
GEO_UNCLASSIFIED = {"龙翔投资控股集团有限公司", "京东用户", "天章长春分公司", "哈市分公司经理", "天章沈阳分公司"}

_archived_prov = {}
for c in snap["customers"]:
    pr = prof_by_id.get(c["cust_id"], {})
    if pr.get("province") and pr["province"] != "未知":
        _archived_prov[_norm_name(c["name"])] = pr["province"]

def infer_province(name):
    if name in GEO_UNCLASSIFIED:
        return "未分类", "人工核定·20261223·暂不计省份"
    if name in GEO_EXCLUDE:
        return None, None
    nn = _norm_name(name)
    if nn in _archived_prov:
        return _archived_prov[nn], "台账档案"
    if "甘南" in name:  # 甘南藏族自治州 → 甘肃
        return "甘肃", "名称地名推断·待核验"
    for kw, prov in {**CITY2PROV, **PROV2PROV}.items():
        if kw in name:
            return prov, "名称地名推断·待核验"
    return None, None

fy_geo = {}
for _rows in snap["fy_month_customers"].values():
    for g in _rows:
        nm = g["name"]
        if nm in fy_geo:
            continue
        prov, basis = infer_province(nm)
        if prov:
            fy_geo[nm] = {"p": prov, "basis": basis}

# ---------- 渠道 / 产品线 ----------
channel = [{"name": ch["name"], "cnt": ch["cnt"], "amt": round(ch["amt"], 2)}
           for ch in snap["dash"]["channel"]]
category = [{"name": cat["name"], "amt": round(cat["amt"], 2),
             "cnt": cat_cnt.get(cat["name"], 0)}
            for cat in snap["dash"]["category"]]

# ---------- 标讯 feed（第二轮采集清单：库内 170 + 联网核验 10 = 180；剥离联系人/电话） ----------
from datetime import datetime
# 两份页面共用导出时点，避免构建跨分钟时出现两个截止判断。
_ASOF = datetime.fromisoformat(snap["meta"]["generated_at"])


def _deadline(value):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(str(value or "").strip().replace("T", " "), fmt)
        except ValueError:
            continue
    return None


feed = []
prov_cnt = Counter()
inq_cat = Counter()

def _push_inquiry(q, mark):
    prov = q.get("province") or "未知"
    cat = q.get("cat_key") or "其他"
    # 口径纪律：临期天数一律按 deadline 现场重算，不信任台账里采集当时算好的 days_left
    # （否则台账停更后，"临期 ≤7 天"会基于旧快照继续出数，属于静默失真）
    end = _deadline(q.get("deadline"))
    dl = (end.date() - _ASOF.date()).days if end else None
    closed = bool(q.get("expired")) or (end is not None and end <= _ASOF)
    feed.append({
        "n": q.get("name") or "未命名标讯",
        "b": q.get("buyer") or "未知采购单位",
        "p": prov,
        "bg": round(q.get("budget") or 0, 2),
        "dl": dl if dl is not None else 0,
        "c": cat,
        "t": (q.get("pub") or "")[5:16],
        "dl_raw": q.get("deadline") or "",
        "dl_type": q.get("deadline_type") or "",
        "src": mark,  # 库内 / 联网核验
        "expired": closed,
        "expired_at_collection": bool(q.get("expired")),
        "window": "已截止" if closed else ("在窗" if end else "待核时点"),
    })
    prov_cnt[prov] += 1
    inq_cat[cat] += 1

for q in collect.get("existing_filtered", []):
    if q.get("inq_id") in _EXCL:
        continue
    _push_inquiry(q, "库内")
for q in collect.get("web_collected", []):
    if q.get("inq_id") in _EXCL:
        continue
    _push_inquiry(q, "联网核验")
# excluded_zhongtie 571 剔除不进看板；web_leads 11 为线索层，不计入商机/标讯 KPI
inq_prov = [[p, n] for p, n in prov_cnt.most_common(10)]
inq_cat_list = [{"name": k, "value": v} for k, v in inq_cat.most_common()]

# ---------- 第二轮客户匹配：按户分组（仅 items 非空）+ 口径台账 ----------
# 2026-12-16 口径修复：投标截止已过（已开标）的标讯不再匹配客户，只保留截止时间晚于当前时刻的在期标讯
_open_keys = {(x["n"], x["dl_raw"], x["bg"]) for x in feed if x["window"] == "在窗"}


def _match_open(item):
    return (item.get("title"), item.get("deadline"), round(item.get("budget") or 0, 2)) in _open_keys


inq_match_groups = []
_m1 = _m2 = 0
_match_pruned = 0
for cname, rec in matchdoc.get("matches", {}).items():
    _all_items = rec.get("items") or []
    items = [it for it in _all_items if _match_open(it)]
    _match_pruned += len(_all_items) - len(items)
    if not items:
        continue
    grp_items = []
    for it in items[:5]:  # 每组 ≤5 条
        lvl = it.get("level") or ""
        if lvl == "M1":
            _m1 += 1
        elif lvl == "M2":
            _m2 += 1
        strat = it.get("strategy") or {}
        grp_items.append({
            "inq_id": it.get("inq_id") or "",
            "title": it.get("title") or "",
            "buyer": it.get("buyer") or "",
            "province": it.get("province") or "",
            "cat": it.get("cat_key") or "",
            "budget": round(it.get("budget") or 0, 2),
            "deadline": it.get("deadline") or "",
            "deadline_type": it.get("deadline_type") or "",
            "level": lvl,
            "reason": it.get("reason") or "",
            "evidence": it.get("evidence") or "",
            "next": strat.get("next") or "",
        })
    inq_match_groups.append({
        "name": cname,
        "grade": rec.get("grade") or "",
        "state": rec.get("match_state") or "",
        "items": grp_items,
    })

_mcal = matchdoc.get("caliber", {})
_ev = [q for q in collect.get("existing_valid", [q for q in collect.get("existing_filtered", []) if not q.get("expired")])
       if q.get("inq_id") not in _EXCL]
_ee = collect.get("existing_expired", [q for q in collect.get("existing_filtered", []) if q.get("expired")])
_wv = [q for q in collect.get("web_collected", []) if q.get("inq_id") not in _EXCL]
_we = collect.get("web_expired", [])
inq_caliber = {
    "public": len(feed),
    "existing": len(collect.get("existing_filtered", [])),
    "existing_valid": len(_ev),
    "existing_expired": len(_ee),
    "web": len(_wv),
    "web_expired": len(_we),
    "valid_at_collection": len(_ev) + len(_wv),
    "valid_total": sum(x["window"] == "在窗" for x in feed),
    "unknown_deadline": sum(x["window"] == "待核时点" for x in feed),
    "expired_total": len(_ee) + len(_we),
    "leads": len(collect.get("web_leads", [])),
    "excluded_non_target": len(_EXCL),
    "matched_items": sum(len(g["items"]) for g in inq_match_groups),
    "matched_customers": len(inq_match_groups),
    "m1": _m1,
    "m2": _m2,
    "match_pruned_expired": _match_pruned,
    "residual_tiejian": _mcal.get("residual_tiejian", 83),
    "alternative_filtered": _mcal.get("alternative_filtered", 87),
    "note": "在窗按快照时点重算，采集时已过期或时点不明均不入选。过期总量含展示池外记录。客户分组剔除已截止、时点不明或未在展示池找到的匹配 %d 条；与台账/v37/后台三套业绩口径不相加" % _match_pruned,
}

# ---------- 匹配等级 / 商机 ----------
match_cnt = Counter(m["match_level"] for m in snap["v37_match"])
match = [{"name": k, "value": v} for k, v in sorted(match_cnt.items())]
opp_cnt = Counter(o["stage"] or "线索" for o in snap["opportunities"])
opp = [{"name": k, "value": v} for k, v in opp_cnt.most_common()]
opp_list = [{
    "id": o["opp_id"], "cust": o.get("cust_id", ""),
    "demand": o.get("demand", ""), "budget": o.get("budget", ""),
    "risk": o.get("risk", ""), "owner": o.get("owner_role", ""),
    "next": o.get("next_task", ""), "src": o.get("source", ""),
    "date": o.get("source_date", ""), "verify": o.get("verify_status", ""),
    "approval": o.get("approval_status", ""),
} for o in snap["opportunities"]]

match_reason = [{
    "inq": m.get("inq_id", ""), "level": m.get("match_level", ""),
    "status": m.get("status", ""), "geo": m.get("dim_geo", ""),
    "cat": m.get("dim_category", ""), "hist": m.get("dim_history", ""),
    "reason": m.get("reason", ""), "note": m.get("note", ""),
    "src": m.get("source", ""), "at": (m.get("matched_at") or "")[:16],
} for m in snap["v37_match"]]

# ---------- 七岗任务：状态归一 ----------
STATUS_MAP = {
    "已完成": "已完成",
    "进行中": "进行中",
    "跟踪中": "进行中",
    "阻断": "阻断-待授权",
    "阻断-待授权": "阻断-待授权",
}
roles = defaultdict(Counter)
for t in snap["tasks"]:
    role = (t["role"] or "未知").split("/")[0]
    st = STATUS_MAP.get(t["status"], "待启动")
    roles[role][st] += 1
roles_out = {r: dict(c) for r, c in sorted(roles.items())}

# ---------- 告警 / 审批 / 台账日志 ----------
alerts = [{
    "id": a["alert_id"], "t": a["type"], "d": a.get("description", ""),
    "src": a.get("source", ""), "scope": a.get("scope", ""),
    "method": a.get("method", ""), "o": a.get("owner", ""),
    "s": a.get("status", ""), "rul": a.get("ruling", ""), "at": a.get("created_at", ""),
} for a in snap["alerts"]]
approvals = [{
    "id": p["apr_id"], "obj": p.get("obj", ""), "act": p.get("action", ""),
    "s": p.get("status", ""), "apr": p.get("approver", ""),
    "period": p.get("period", ""), "receipt": p.get("receipt", ""),
    "src": p.get("source", ""),
} for p in snap["approvals"]]
log = []
for a in sorted(snap["audit_log"], key=lambda x: x["log_id"], reverse=True)[:120]:
    log.append({
        "id": str(a["log_id"]),
        "tb": a["table_name"],
        "ch": a["change_type"],
        "t": (a.get("after_summary") or a.get("before_summary") or "")[:60],
    })

# 各岗审计工作记录：按岗位去重任务、保留最近时间（真实操作记录，非在线心跳）
agent_logs = defaultdict(list)
for a in snap["audit_log"]:
    role = (a.get("role") or "未知").split("/")[0]
    agent_logs[role].append({"task": a.get("task", ""), "at": a.get("changed_at", ""),
                             "type": a.get("change_type", "")})
agent_activity = {}
for role, logs in agent_logs.items():
    seen = {}
    for l in logs:
        t = l["task"]
        if not t:
            continue
        if t not in seen or l["at"] > seen[t]["at"]:
            seen[t] = l
    agent_activity[role] = {"logs": sorted(seen.values(), key=lambda x: x["at"], reverse=True)[:8]}

# 六岗任务台账：直接读 agent_tasks 表（各岗收工自助发布的任务卡）
# 2026-12-14 修：此前 build 只读 audit_log，任务卡写进了表却没进快照 → 看板看不到六岗今天干了什么
try:
    _c3 = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True)
    _c3.row_factory = sqlite3.Row
    _tk = _c3.execute("""select task_id, role, title, status, result, source, created_at, updated_at
                         from agent_tasks order by updated_at desc, rowid desc limit 300""").fetchall()
    _c3.close()
except Exception as _e:
    print('  ! agent_tasks 读取失败:', _e)
    _tk = []

_today = (snap["meta"].get("generated_at") or "")[:10]
_seen_task = set()
_flat = []
for r in _tk:
    role = (r["role"] or "未标注").split("/")[0]
    k = (role, r["task_id"])
    if k in _seen_task:
        continue
    _seen_task.add(k)
    _flat.append({"id": r["task_id"], "role": role, "title": r["title"],
                  "status": r["status"] or "", "result": (r["result"] or "")[:180],
                  "src": r["source"] or "", "at": (r["updated_at"] or "")[:19],
                  "today": (r["updated_at"] or "")[:10] == _today})

_board = {}
for t in _flat:
    _board.setdefault(t["role"], []).append(t)
task_board = {r: {"items": v[:4], "today_n": sum(1 for x in v if x["today"]),
                  "total_n": len(v), "last_at": v[0]["at"] if v else ""}
              for r, v in _board.items()}

k = snap["dash"]["kpi"]
D = {
    "meta": {
        "generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "source": snap["meta"]["source"],
        "deploy": snap["meta"]["deploy"],
        "open_items": strategy.get("meta", {}).get("open_items", []),
    },
    "gen": snap["meta"]["generated_at"],
    "kpi": {
        "valid_amt": k["valid_amt"], "valid_cnt": k["valid_cnt"],
        "cust_cnt": k["cust_cnt"], "aov": k["aov"],
        "repurchase_cust": k["repurchase_cust"],
        "approval_pending": k["approval_pending"],
        "check_pending": k["check_pending"], "alert_open": k["alert_open"],
        "opp_cnt": k["opp_cnt"], "card_cnt": k["card_cnt"],
    },
    "monthly": snap["dash"]["monthly"],
    "backend": snap["backend"],
    "channel": channel,
    "category": category,
    "tier": [{"name": t, "value": n} for t, n in sorted(tier.items())],
    "cust": cust,
    "fy_geo": fy_geo,
    "concentration": concentration,
    "v37m": snap["v37_summary"]["monthly"],
    "v37cats": snap["v37_summary"]["cats"],
    "jd": snap["v37_summary"]["jd"],
    "jw": snap["v37_summary"]["jw"],
    "feed": feed,
    "frontier": (lambda p: json.load(open(p, encoding='utf-8')) if os.path.exists(p) else [])(os.path.join(DATA, 'frontier.json')),
    "innov": (lambda p: json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {"fetched_at": "", "source": "", "items": []})(os.path.join(DATA, 'innov.json')),
    "daily_push": (lambda p: json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {"updated_at": "", "source": "每日认知拓展 · 维果茨基近地发展区（ZPD）", "latest_date": "", "items": []})(os.path.join(DATA, 'daily_push.json')),
    "inq_n": len(feed),
    "inq_prov": inq_prov,
    "inq_cat": inq_cat_list,
    "inq_match_groups": inq_match_groups,
    "inq_caliber": inq_caliber,
    "match": match,
    "match_reason": match_reason,
    "opp": opp,
    "opp_list": opp_list,
    "cat_stats": cat_stats,
    "cat_dict": cat_dict,
    "cat_month": cat_month,
    "roles": roles_out,
    "alerts": alerts,
    "approvals": approvals,
    "agent_activity": agent_activity,
    "tasks": _flat[:80],
    "task_board": task_board,
    "tasks_today": _today,
    "log": log,
}

# ---------- fy.json：财年 12 个月（4月→次年3月） ----------
FY_PERIODS = []
for i in range(12):
    m = 4 + i; yy = 2026
    if m > 12:
        m -= 12; yy += 1
    FY_PERIODS.append(f"{yy}-{m:02d}")
LABEL = {p: f"{int(p[5:7])}月" for p in FY_PERIODS}

mc = snap["fy_month_customers"]
PROD_RE = re.compile(r"^(.+?)\s+([\d.]+)\s*$")

def parse_products(main_products):
    """'G采通 111.12、后保物资 5.68'（万元）→ [[品类, 元], ...]"""
    out = []
    if not main_products:
        return out
    for part in str(main_products).split("、"):
        part = part.strip()
        m = PROD_RE.match(part)
        if m:
            out.append([m.group(1).strip(), round(float(m.group(2)) * 10000, 2)])
    return out

months = []
fy_positive = 0.0
fy_negative = 0.0
fy_neg_rows = 0
fy_cust_names = set()

for p in FY_PERIODS:
    rows_c = mc.get(p)
    if not rows_c:
        months.append({"key": p, "label": LABEL[p], "status": "uncovered",
                       "positive": 0, "customerCount": 0, "negRows": 0,
                       "negative": 0, "products": [], "customers": []})
        continue
    customers = []
    prod_agg = defaultdict(float)
    positive = 0.0
    for g in rows_c:
        v = round(g["amt"], 2)
        positive += v
        fy_cust_names.add(g["name"])
        pr = parse_products(g.get("main_products"))
        for label, val in pr:
            prod_agg[label] += val
        fl = first_last.get((g["name"], p), ["", ""])
        customers.append({
            "n": g["name"], "v": v, "rows": g["cnt"],
            "first": fl[0], "last": fl[1], "pr": pr,
        })
    customers.sort(key=lambda x: -x["v"])
    products = [{"label": k, "value": round(v, 2)} for k, v in
                sorted(prod_agg.items(), key=lambda kv: -kv[1])]
    neg = neg_by_period.get(p, {"amt": 0.0, "rows": 0})
    fy_positive += positive
    fy_negative += neg["amt"]
    fy_neg_rows += neg["rows"]
    months.append({
        "key": p, "label": LABEL[p], "status": "data",
        "positive": round(positive, 2), "customerCount": len(customers),
        "negRows": neg["rows"], "negative": round(neg["amt"], 2),
        "products": products, "customers": customers,
    })

FY = {
    "fiscalYear": "FY26",
    "sourceCutoff": "2026-12-02",
    "positive": round(fy_positive, 2),
    "negative": round(fy_negative, 2),
    "net": round(fy_positive + fy_negative, 2),
    "negativeRows": fy_neg_rows,
    "customerCount": len(fy_cust_names),
    "months": months,
}

_SEP = (",", ":")
# ---------- 数据源新鲜度：超期即页面红条 + 验收失败（不靠人自己看日期） ----------
import datetime as _dt

_SLA = {
    "inquiry": ("标讯台账", 3, "select max(pub) from v37_inquiry"),
    "orders": ("订单明细", 2, "select max(order_date) from v37_orders"),
    "backend": ("后台月度", 35, "select max(period) from backend_monthly"),
}


def _max_txt(sql):
    try:
        con = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True, timeout=10)
        try:
            r = con.execute(sql).fetchone()
            return (r[0] or "") if r else ""
        finally:
            con.close()
    except Exception:
        return ""


_today = _dt.date.today()
_fresh = []
for _key, (_label, _sla, _sql) in _SLA.items():
    _as_of = _max_txt(_sql)
    if _key == "backend" and len(_as_of) == 7:
        _as_of = _as_of + "-01"          # 月度期间补齐成日期，按月初计龄
    _age = None
    if _as_of:
        try:
            _age = (_today - _dt.date.fromisoformat(str(_as_of)[:10])).days
        except Exception:
            _age = None
    _fresh.append({
        "module": _key, "label": _label, "as_of": _as_of,
        "age_days": _age, "sla_days": _sla,
        "stale": (_age is None) or (_age > _sla),
    })
_fresh.sort(key=lambda m: -(m["age_days"] if m["age_days"] is not None else 99999))
D["freshness"] = {
    "checked_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "modules": _fresh,
    "stale_count": sum(1 for m in _fresh if m["stale"]),
}

_stale_items = [m for m in _fresh if m["stale"]]
if _stale_items:
    _parts = []
    for m in _stale_items:
        _age_txt = "无更新时间" if m["age_days"] is None else "%d 天未更新" % m["age_days"]
        _parts.append("%s%s（截止 %s）" % (m["label"], _age_txt, m["as_of"] or "未知"))
    STALE_HTML = (
        '<div id="stale-bar" data-stale="%s">'
        'STALE · %s · 这几块数字来自旧快照，引用前先补采</div>'
    ) % (",".join(m["module"] for m in _stale_items), " ｜ ".join(_parts))
else:
    STALE_HTML = ""

# ---------- 口径注册表：每个数字标出能否相加（can_sum=false 即禁止参与任何合计） ----------
# 2026-12-14 05 核实结论（见 reports/口径核实_20261214.md）：
#   v37_orders 全表 sum(amount) = 20,944,677.96 是【重复计数】——
#   一单多 SKU 时，整单金额被重复写到每一行（2671 单 SKU 行 amount 完全相同）。
#   正确整单额 = 按 order_code 去重 = 13,226,741.77，与 FY 正向聚合完全一致（差 0.00）。
#   差额 7,717,936.19 全部来自 585 个重复行的重复累加，不是口径未打通、不是客户缺失。
_DEDUP_AMT = round(sum(m.get("amt") or 0 for m in snap["v37_summary"]["monthly"]), 2)
try:
    _con2 = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True, timeout=10)
    _v37_row_amt = round(_con2.execute('select row_amt from v_src_v37_rows').fetchone()[0], 2)
    _amb = _con2.execute("""select count(*), round(sum(s)-sum(f),2) from (
        select order_code, count(distinct amount) d, sum(amount) s, (select amount from v37_orders v2
          where v2.order_code=v1.order_code limit 1) f
        from v37_orders v1 group by order_code having count(distinct amount)>1)""").fetchone()
    _con2.close()
except Exception:
    _v37_row_amt, _amb = _DEDUP_AMT, (0, 0)

_order_date = _max_txt("select max(order_date) from v37_orders") or "待核"
_backend_period = max((m["period"] for m in snap["backend"]["monthly"]), default="待核")
_order_count = sum(m.get("cnt", 0) for m in snap["v37_summary"]["monthly"])
D["metrics"] = [
    {"id": "fy_net", "label": "FY 净额", "value": FY["net"], "unit": "元",
     "can_sum": False, "as_of": _order_date, "source": "v37_orders 去重整单 + orders 红冲",
     "definition": "正向合计 + 红冲负向合计；负向行计入、不剔除；红冲 %d 笔" % FY["negativeRows"]},
    {"id": "orders_dedup_amt", "label": "v37 去重整单额（唯一正确的订单金额口径）",
     "value": _DEDUP_AMT, "unit": "元", "can_sum": False, "as_of": _order_date,
     "source": "v37_orders GROUP BY order_code",
     "definition": "按 order_code 去重。存在同单异额或财年差异时须先对账"},
    {"id": "v37_row_amt", "label": "v37 全表行金额（重复计数，仅审计）",
     "value": _v37_row_amt, "unit": "元", "can_sum": False, "redundant": True,
     "as_of": _order_date, "source": "v_src_v37_rows（全表 sum）",
     "definition": "一单多 SKU 时整单金额被重复写到每行，全表求和会重复累加；"
                   "比去重整单额多 %s，禁止当业绩、禁止与任何数字相加"
                   % (round(_v37_row_amt - _DEDUP_AMT, 2))},
    {"id": "backend_amt", "label": "后台实取金额", "value": snap["backend"]["total"]["amt"],
     "unit": "元", "can_sum": False, "as_of": _backend_period, "source": "backend_monthly",
     "definition": "后台含取消和在途。后台金额减台账去重金额为 %+.2f 元，核对期间后再解释差异" % (snap["backend"]["total"]["amt"]-_DEDUP_AMT)},
    {"id": "backend_cnt", "label": "后台订单数", "value": snap["backend"]["total"]["cnt"],
     "unit": "单", "can_sum": False, "as_of": _backend_period, "source": "backend_monthly",
     "definition": "后台单数减台账去重单数为 %+d 单，两套口径不可加总" % (snap["backend"]["total"]["cnt"]-_order_count)},
]
D["metrics_policy"] = {"allow_sum": [], "note": "登记在此的 id 才允许参与合计；不在名单一律禁止相加"}

# 口径分叉必须显式登记（与去重整单额比，比全表行金额才是有意义的对照）
_gap = round(abs(_DEDUP_AMT - FY["positive"]), 2)
if _gap > 0.01:
    D["metrics"].append({
        "id": "fy_net_gap", "label": "去重整单额与 FY 正向之差",
        "value": _gap, "unit": "元", "can_sum": False, "open": True,
        "as_of": _order_date, "source": "v37_orders GROUP BY order_code − snapshot.fy_month_customers",
        "definition": "去重整单额 %s vs FY 正向聚合 %s，差 %s，待 05 逐条核"
                      % (_DEDUP_AMT, FY["positive"], _gap),
    })

# 22 单拆行金额不一致：GROUP BY 取任意行，存在 614,236.92 的不确定区间，必须显式登记
if _amb and _amb[0]:
    D["metrics"].append({
        "id": "dedup_ambiguous", "label": "拆行金额不一致的订单（待核）",
        "value": int(_amb[0]), "unit": "单", "can_sum": False, "open": True,
        "as_of": _order_date, "source": "v37_orders GROUP BY order_code HAVING count(distinct amount)>1",
        "definition": "这 %d 单同一 order_code 下金额不同，请逐单核对来源。"
                      "当前按任意一行取值，行求和与首行差 %s 元，当前汇总含待核值，不可直接对外引用"
                      % (int(_amb[0]), _amb[1]),
    })

json.dump(D, open(os.path.join(DATA, 'snapshot.json'), "w", encoding="utf-8"),
          ensure_ascii=False, separators=_SEP)
json.dump(FY, open(os.path.join(DATA, 'fy.json'), "w", encoding="utf-8"),
          ensure_ascii=False, separators=_SEP)

print("D: cust", len(D["cust"]), "feed", len(D["feed"]), "roles", len(D["roles"]),
      "alerts", len(D["alerts"]), "log", len(D["log"]))
print("D.tier:", dict(tier))
print("FY: positive", FY["positive"], "negative", FY["negative"],
      "net", FY["net"], "negRows", FY["negativeRows"], "cust", FY["customerCount"])
for m in months:
    print(" ", m["key"], m["status"], m["positive"], m["customerCount"],
          "neg", m["negative"], m["negRows"])

# ---------- 内联注入单文件（替代 subprocess 二次起 Python，少一次进程冷启动） ----------
def _dump_json(path):
    return json.dumps(json.load(open(path, encoding="utf-8")),
                      ensure_ascii=False, separators=_SEP)

def _script_json(path):
    """给 <script type="application/json"> 用的原文：不额外转义引号（体积不变），
    仅把 </ 写成 <\\/ 防止提前闭合 script 标签（JSON 里 \\/ 合法，解析后仍是 /）。
    含 <!-- 或 ]]> 的数据会破坏 script 数据块语义，直接中断构建，避免静默出错。"""
    txt = _dump_json(path)
    for bad in ("<!--", "]]>"):
        assert bad not in txt, "数据含 %r，无法安全内联到 script 块" % bad
    return txt.replace("</", "<\\/")

tpl = open(os.path.join(NC, 'src', 'template.html'), encoding="utf-8").read()
for _k in ("__D__", "__FY__", "__MAP__", "__STALEBAR__"):
    assert _k in tpl, "模板缺少占位符 " + _k
tpl = (tpl.replace("__D__", _script_json(os.path.join(DATA, 'snapshot.json')))
          .replace("__FY__", _script_json(os.path.join(DATA, 'fy.json')))
          .replace("__MAP__", _script_json(os.path.join(NC, 'src', 'china-map.json')))
          .replace("__STALEBAR__", STALE_HTML))
os.makedirs(os.path.join(NC, 'dist'), exist_ok=True)
open(os.path.join(NC, 'dist', 'index.html'), "w", encoding="utf-8").write(tpl)

# ---------- 同步为中台默认首页（/ 入口）；旧版留存 legacy.html ----------
import shutil
shutil.copyfile(os.path.join(NC, 'dist', 'index.html'), os.path.join(ROOT, 'index.html'))
print("built dist/index.html", len(tpl), "bytes")
print("default index.html synced <- nightcity/dist/index.html")

# ---------- 同步刷新 gzip 预压缩产物，供 serve.py 直接发送 ----------
# 统一走 serve.py 的 prepress()（覆盖整张白名单），否则重建后快照 .gz 仍是旧的，
# serve.py 的「.gz 过期即回退」会把快照退回未压缩传输，白丢压缩收益。
_gz_done = False
try:
    import sys as _sys
    if ROOT not in _sys.path:
        _sys.path.insert(0, ROOT)
    import serve as _serve
    _raw_total, _gz_total = _serve.prepress(ROOT, verbose=False)
    _gz_done = True
    print("gzip prepress via serve.py: %d -> %d bytes (%.1f%%)"
          % (_raw_total, _gz_total, (_gz_total / _raw_total * 100) if _raw_total else 0))
except Exception as _e:
    print("serve.prepress unavailable:", _e)

if not _gz_done:
    import gzip as _gz
    for _p in (os.path.join(NC, 'dist', 'index.html'), os.path.join(ROOT, 'index.html')):
        try:
            _raw = open(_p, "rb").read()
            _body = _gz.compress(_raw, 9)
            with open(_p + ".gz", "wb") as _f:
                _f.write(_body)
            print("gzip", _p, len(_raw), "->", len(_body), "bytes")
        except Exception as _e2:
            print("gzip skipped:", _p, _e2)
