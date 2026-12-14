# -*- coding: utf-8 -*-
r"""
V2.2 客户经营分析复算脚本 —— 02杨炒粉·客户研究员
=================================================================
口径基准（build_spec_V22.md）：
- 只读 V2.1 底座 CSV，客户级指标全部从 CSV 自行复算，不抄 V2.1 摘要。
- 有效口径：剔除 deliver_status=已取消；全口径含取消；两套分列不相加。
- cust_id 为联系人归并键，非成交主体；所有排名/分层为【联系人级·候选】，
  不覆盖 dim_customer 现有档案（cust_tier / m_score 等留空不动）。
- 复购：≥2 笔有效订单（全周期口径，非跨期复购率）。
- 沉默参考：距基准日 >180 天无有效订单（兜底口径，未套 1.5×间隔倍数）。
- 技术：Python 3.13 仅标准库；CSV 一律 utf-8-sig 读写；禁 pandas。

输入（只读）：
  V2.1\02_迁入数据表\fact_order.csv / fact_order_line.csv / dim_customer.csv / dim_sku.csv
  V2.1\03_底稿与脚本\02_merge_review2_result.json（异常键线索，只读引用）

输出（写入 V2.2）：
  07_数据补缺及质检\v22_customer_stat.json   派生统计留痕
  02_客户经营分析\C_客户分层候选表.csv       UTF-8 BOM，字段按规格第五节
"""

import csv
import io
import os
import re
import json
import datetime
import collections
import statistics

# ---------------------------------------------------------------- 路径
BASE_V21 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
V21_ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
REVIEW2_JSON = os.path.join(V21_ROOT, "03_底稿与脚本", "02_merge_review2_result.json")
ROOT_V22 = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.2_真实经营诊断与增长作战战役"
OUT_07 = os.path.join(ROOT_V22, "07_数据补缺及质检")
OUT_02 = os.path.join(ROOT_V22, "02_客户经营分析")

BASELINE = datetime.date(2026, 11, 28)
RECENT_DAYS = 90
SILENT_DAYS = 180

C_CSV_HEADER = [
    "cust_id", "暂定名称", "渠道", "省份", "城市", "有效订单数", "有效金额",
    "首单日期", "最近成交日期", "采购间隔天数", "采购SKU数", "复购次数",
    "活跃状态", "候选分层", "分层依据", "数据可信度", "待核验事项", "证据来源",
]


def load_csv(name):
    with io.open(os.path.join(BASE_V21, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_date(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s[:10])
    except ValueError:
        return None


def fnum(s):
    try:
        return float(s or 0)
    except ValueError:
        return 0.0


# ---------------------------------------------------------------- 读取
orders = load_csv("fact_order.csv")
lines = load_csv("fact_order_line.csv")
customers = load_csv("dim_customer.csv")
skus = load_csv("dim_sku.csv")

sku_name = {r["sku_id"]: r["sku_name"] for r in skus}

# V2.1 异常键线索（只读引用，规则命中数≠真实错误数）
review2 = {}
if os.path.exists(REVIEW2_JSON):
    with io.open(REVIEW2_JSON, encoding="utf-8") as f:
        review2 = json.load(f)


def _ids(key):
    out = set()
    for x in review2.get(key, []):
        if isinstance(x, dict):
            out.add(x.get("cust_id"))
        else:
            out.add(x)
    return {i for i in out if i}


MASKED = _ids("masked_phone")
ANOMALY_NAME = _ids("anomaly_name")
UNIT_CONTACT = _ids("unit_name_contacts")
CITY_ANOMALY = _ids("city_anomaly")
REMARK_NAME = _ids("person_with_remark")

# ---------------------------------------------------------------- 口径拆分
valid_orders = [o for o in orders if o["deliver_status"] != "已取消"]
cancel_orders = [o for o in orders if o["deliver_status"] == "已取消"]

valid_by_cust = collections.defaultdict(list)
all_by_cust = collections.defaultdict(list)
for o in orders:
    all_by_cust[o["cust_id"]].append(o)
for o in valid_orders:
    valid_by_cust[o["cust_id"]].append(o)

order_to_cust = {o["order_id"]: o["cust_id"] for o in orders}

# 订单行 → 客户 SKU 集合
cust_sku = collections.defaultdict(set)
line_by_order = collections.defaultdict(list)
for ln in lines:
    line_by_order[ln["order_id"]].append(ln)
    cid = order_to_cust.get(ln["order_id"])
    if cid:
        cust_sku[cid].add(ln["sku_id"])

# ---------------------------------------------------------------- 逐客户复算
records = {}
for c in customers:
    cid = c["cust_id"]
    vords = valid_by_cust.get(cid, [])
    aords = all_by_cust.get(cid, [])

    amt_valid = round(sum(fnum(o["order_amt"]) for o in vords), 2)
    amt_all = round(sum(fnum(o["order_amt"]) for o in aords), 2)
    n_valid = len(vords)
    n_all = len(aords)
    n_cancel = n_all - n_valid

    dates = [parse_date(o["order_date"]) for o in vords]
    dates = [d for d in dates if d is not None]
    first_d = min(dates) if dates else None
    last_d = max(dates) if dates else None

    # 首单/最近成交日期：优先有效订单实算；无有效日期时回退 dim 留档值
    first_str = first_d.isoformat() if first_d else (c["first_deal_date"] or "")
    last_str = last_d.isoformat() if last_d else (c["last_deal_date"] or "")

    # 采购间隔：相邻有效成交单平均间隔（天），不足 2 单留空
    interval = ""
    if len(dates) >= 2:
        sd = sorted(dates)
        gaps = [(b - a).days for a, b in zip(sd, sd[1:])]
        interval = round(sum(gaps) / len(gaps), 1)

    sku_ids = cust_sku.get(cid, set())
    sku_cnt = len(sku_ids)
    sku_names = sorted({sku_name[s] for s in sku_ids if sku_name.get(s)})

    channel = ""
    if aords:
        channel = sorted({o["platform_channel"] for o in aords})[0]

    # ---- 键质量标记（规则派生，待核实）
    phone = (c["cust_short_name"] or "").strip()
    name = (c["cust_name"] or "").strip()
    is_masked = cid in MASKED or "*" in phone
    is_placeholder_phone = phone == "1"
    is_anomaly_name = cid in ANOMALY_NAME
    is_unit = cid in UNIT_CONTACT
    is_city_anom = cid in CITY_ANOMALY
    is_remark = cid in REMARK_NAME
    defective = is_masked or is_placeholder_phone or is_anomaly_name

    # ---- 活跃状态
    if n_valid == 0:
        active = "仅取消单"
        days_since = None
    elif last_d is None:
        active = "待核实(无日期)"
        days_since = None
    else:
        days_since = (BASELINE - last_d).days
        if days_since <= RECENT_DAYS:
            active = "近期成交"
        elif days_since <= SILENT_DAYS:
            active = "活跃"
        else:
            active = "沉默"

    repurchase = n_valid >= 2
    repurchase_times = max(0, n_valid - 1)

    # ---- 数据可信度
    if is_masked or is_placeholder_phone or is_anomaly_name:
        credibility = "低"
    elif is_unit or is_remark or is_city_anom:
        credibility = "中"
    else:
        credibility = "较高"

    # ---- 待核验事项
    pending = ["联系人层级建档，交易主体未核验（无证件号/单位全称），排名与分层均为候选建议"]
    if is_masked:
        pending.append("掩码电话不可作归并/查重依据，待业务补全明文号码")
    if is_placeholder_phone:
        pending.append("占位电话「1」待业务补录")
    if is_anomaly_name:
        pending.append("泛称/单字/纯数字姓名待补全")
    if is_unit:
        pending.append("单位/部队抬头主体身份、法人关系与隶属层级待核验")
    if is_remark:
        pending.append("姓名夹带备注/数字/信箱号，清洗规则待确认")
    if is_city_anom:
        pending.append("城市解析残留「省」前缀，待地址字典复核")
    if last_d is None and n_valid > 0:
        pending.append("存在无日期有效订单，成交日期待补录")
    if n_valid == 0:
        pending.append("仅出现在取消单，无有效成交，主体与需求待核实")

    records[cid] = {
        "cust_id": cid,
        "name": name,
        "phone": phone,
        "channel": channel,
        "province": c["province"] or "",
        "city": c["city"] or "",
        "n_valid": n_valid,
        "amt_valid": amt_valid,
        "n_all": n_all,
        "n_cancel": n_cancel,
        "amt_all": amt_all,
        "first_date": first_str,
        "last_date": last_str,
        "interval": interval,
        "sku_cnt": sku_cnt,
        "sku_names": sku_names,
        "repurchase": repurchase,
        "repurchase_times": repurchase_times,
        "active": active,
        "days_since": days_since,
        "is_masked": is_masked,
        "is_placeholder_phone": is_placeholder_phone,
        "is_anomaly_name": is_anomaly_name,
        "is_unit": is_unit,
        "is_city_anom": is_city_anom,
        "is_remark": is_remark,
        "defective": defective,
        "credibility": credibility,
        "pending": pending,
    }

# ---------------------------------------------------------------- 分层规则（候选建议）
# 规则综合：有效金额 / 订单频次 / 最近成交 / 复购 / 采购商品数；
# 占位值、掩码电话、异常姓名、主体存疑（单位抬头）联系人最高只能 B 档并标待核验。
def assign_tier(r):
    if r["n_valid"] == 0:
        return "D", "仅取消单无有效成交"

    amt, n = r["amt_valid"], r["n_valid"]
    rep = r["repurchase"]
    silent = r["active"] in ("沉默", "待核实(无日期)")
    breadth = r["sku_cnt"]

    reasons = []
    if amt >= 100000:
        reasons.append("金额头部")
    if n >= 5:
        reasons.append("高频成交")
    if rep:
        reasons.append("有复购")
    if breadth >= 5:
        reasons.append("采购品类较宽")
    if silent:
        reasons.append("近期未成交")

    # 原始档位
    if amt >= 100000 and n >= 5 and rep and not silent:
        raw = "S"
    elif (amt >= 30000 and n >= 3 and rep) or (amt >= 100000 and not silent):
        raw = "A"
    elif amt >= 10000 or n >= 2:
        raw = "B"
    elif amt >= 1000:
        raw = "C"
    else:
        raw = "D"

    # 沉默客户不得进 S；高价值沉默降一档
    if raw == "S" and silent:
        raw = "A"
    if raw == "A" and silent:
        raw = "B"

    # 键缺陷 / 主体存疑封顶 B（按档位秩 S<A<B<C<D 比较）
    rank = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4}
    cap = "B" if (r["defective"] or r["is_unit"]) else None
    tier = raw
    cap_note = ""
    if cap and rank[raw] < rank[cap]:
        tier = cap
        cap_note = "；键质量/主体存疑，按规则封顶 B 档"

    basis = "、".join(reasons) if reasons else "小额单次成交"
    return tier, basis + cap_note


for r in records.values():
    tier, basis = assign_tier(r)
    r["tier"] = tier
    r["tier_basis"] = basis

# ---------------------------------------------------------------- 汇总对账
def amt_sum(rows):
    return round(sum(r["amt_valid"] for r in rows), 2)


valid_records = [r for r in records.values() if r["n_valid"] > 0]
rep_records = [r for r in valid_records if r["repurchase"]]
single_records = [r for r in valid_records if not r["repurchase"]]
silent_records = [r for r in valid_records if r["active"] == "沉默"]
recent_records = [r for r in valid_records if r["active"] == "近期成交"]
active_records = [r for r in valid_records if r["active"] == "活跃"]

anchors = {
    "全口径_订单数": len(orders),
    "全口径_金额": round(sum(fnum(o["order_amt"]) for o in orders), 2),
    "有效口径_订单数": len(valid_orders),
    "有效口径_金额": amt_sum(valid_records),
    "取消_订单数": len(cancel_orders),
    "取消_金额": round(sum(fnum(o["order_amt"]) for o in cancel_orders), 2),
    "建档联系人数": len(customers),
    "有效成交联系人数": len(valid_records),
    "仅取消单联系人数": len(records) - len(valid_records),
    "复购联系人数": len(rep_records),
    "复购有效订单数": sum(r["n_valid"] for r in rep_records),
    "仅一单联系人数": len(single_records),
    "复购占比_联系人": round(len(rep_records) / len(valid_records) * 100, 2),
    "沉默_180天以上_人数": len(silent_records),
    "近期成交_90天内_人数": len(recent_records),
    "活跃_91_180天_人数": len(active_records),
    "无日期有效单联系人数": sum(1 for r in valid_records if r["active"] == "待核实(无日期)"),
}

# 渠道拆分（有效口径）
chan = collections.defaultdict(lambda: {"订单数": 0, "金额": 0.0, "联系人数": set()})
for o in valid_orders:
    ch = chan[o["platform_channel"]]
    ch["订单数"] += 1
    ch["金额"] += fnum(o["order_amt"])
    ch["联系人数"].add(o["cust_id"])
channel_split = {
    k: {"订单数": v["订单数"], "金额": round(v["金额"], 2), "联系人数": len(v["联系人数"])}
    for k, v in chan.items()
}

# 金额分档
amt_bands = [(100000, 10**12, "≥10万元"), (30000, 100000, "3万–10万元"),
             (10000, 30000, "1万–3万元"), (3000, 10000, "3千–1万元"),
             (1000, 3000, "1千–3千元"), (0, 1000, "<1千元")]
amount_band_stat = []
for lo, hi, label in amt_bands:
    g = [r for r in valid_records if lo <= r["amt_valid"] < hi]
    amount_band_stat.append({
        "档位": label, "联系人数": len(g), "金额合计": amt_sum(g),
        "金额占比": round(amt_sum(g) / anchors["有效口径_金额"] * 100, 2),
        "复购人数": sum(1 for r in g if r["repurchase"]),
    })

# 频次分档
freq_bands = [(20, 10**9, "≥20单"), (10, 20, "10–19单"), (5, 10, "5–9单"),
              (2, 5, "2–4单"), (1, 2, "1单")]
freq_band_stat = []
for lo, hi, label in freq_bands:
    g = [r for r in valid_records if lo <= r["n_valid"] < hi]
    freq_band_stat.append({"档位": label, "联系人数": len(g), "订单数": sum(r["n_valid"] for r in g)})

# 采购商品数分档
sku_bands = [(10, 10**9, "≥10种"), (5, 10, "5–9种"), (2, 5, "2–4种"), (1, 2, "1种"), (0, 1, "无明细")]
sku_band_stat = []
for lo, hi, label in sku_bands:
    g = [r for r in valid_records if lo <= r["sku_cnt"] < hi]
    sku_band_stat.append({"档位": label, "联系人数": len(g)})

# 省份分布
prov_stat = collections.Counter(r["province"] or "(空)" for r in valid_records)
province_top = [{"省份": k, "联系人数": v} for k, v in prov_stat.most_common(15)]

# 首单时段分布（只标注首单年份，不算新增客户数/流失率）
def year_of(s):
    return (s or "")[:4] or "无日期"

first_year = collections.Counter(year_of(r["first_date"]) for r in valid_records)
first_year_stat = [{"首单年份": k, "联系人数": v} for k, v in sorted(first_year.items())]

# 近 90 天对照窗（2026-08-30 ~ 2026-11-28，无日期单不计入）
recent_window_start = datetime.date(2026, 8, 30)
recent_window_orders = [o for o in valid_orders if parse_date(o["order_date"]) and parse_date(o["order_date"]) >= recent_window_start]
recent_window_cust = {o["cust_id"] for o in recent_window_orders}
recent_window_stat = {
    "窗口": "2026-08-30 ~ 2026-11-28（90 天）",
    "订单数": len(recent_window_orders),
    "金额": round(sum(fnum(o["order_amt"]) for o in recent_window_orders), 2),
    "成交联系人数": len(recent_window_cust),
}

# 沉默客户金额 TOP20（名单摘要，联系人级·候选）
silent_top = sorted(silent_records, key=lambda r: -r["amt_valid"])[:20]

# 复购结构
rep_orders = sorted((r["n_valid"] for r in rep_records), reverse=True)
rep_amount = amt_sum(rep_records)
rep_interval_vals = [r["interval"] for r in rep_records if isinstance(r["interval"], float)]
repurchase_stat = {
    "复购联系人数": len(rep_records),
    "复购有效订单数": sum(r["n_valid"] for r in rep_records),
    "复购金额合计": rep_amount,
    "复购金额占比": round(rep_amount / anchors["有效口径_金额"] * 100, 2),
    "复购订单占比": round(anchors["复购有效订单数"] / anchors["有效口径_订单数"] * 100, 2),
    "平均采购间隔参考_天": round(statistics.mean(rep_interval_vals), 1) if rep_interval_vals else None,
    "复购频次分布": {
        "2单": sum(1 for r in rep_records if r["n_valid"] == 2),
        "3–4单": sum(1 for r in rep_records if 3 <= r["n_valid"] <= 4),
        "5–9单": sum(1 for r in rep_records if 5 <= r["n_valid"] <= 9),
        "≥10单": sum(1 for r in rep_records if r["n_valid"] >= 10),
    },
    "人均有效订单": round(statistics.mean(rep_orders), 2),
}

# 沉默结构
silent_amount = amt_sum(silent_records)
silent_stat = {
    "沉默人数": len(silent_records),
    "沉默金额合计": silent_amount,
    "沉默金额占比": round(silent_amount / anchors["有效口径_金额"] * 100, 2),
    "沉默中复购人数": sum(1 for r in silent_records if r["repurchase"]),
    "沉默中掩码电话人数": sum(1 for r in silent_records if r["is_masked"]),
    "沉默中占位/异常键人数": sum(1 for r in silent_records if r["is_placeholder_phone"] or r["is_anomaly_name"]),
    "沉默中单位抬头人数": sum(1 for r in silent_records if r["is_unit"]),
}

# 品类归并（关键词粗分，品类主数据未建；JW 2150 单无明细，覆盖率为下限）
CAT_RULES = [
    ("纸品耗材", ["纸", "硒鼓", "墨盒", "碳粉", "墨粉", "色带"]),
    ("文具办公", ["笔", "本", "文件夹", "档案", "订书", "胶水", "尺", "剪刀", "书签", "印泥", "装订", "笔记本", "便签"]),
    ("清洁日化", ["拖把", "抹布", "清洁", "洗涤", "洗手液", "纸巾", "垃圾袋", "垃圾桶", "扫把", "海绵", "洗洁精", "消毒液", "毛巾"]),
    ("劳保防护", ["手套", "口罩", "安全帽", "防护", "劳保", "围裙", "护目镜"]),
    ("餐厨饮水", ["杯", "壶", "饮水机", "餐", "厨", "碗", "筷", "桶", "水杯", "茶"]),
    ("户外车载", ["车", "伞", "帐篷", "户外", "擦车"]),
]


def cat_of(name):
    for cat, kws in CAT_RULES:
        if any(k in name for k in kws):
            return cat
    return "其他/待分类"


cat_agg = collections.defaultdict(lambda: {"行金额": 0.0, "销量": 0, "订单行次": 0, "客户数": set(), "SKU数": set()})
valid_order_ids = {o["order_id"] for o in valid_orders}
for ln in lines:
    if ln["order_id"] not in valid_order_ids:
        continue
    name = sku_name.get(ln["sku_id"], "")
    cat = cat_of(name)
    a = cat_agg[cat]
    a["行金额"] += fnum(ln["line_amt"])
    a["销量"] += int(fnum(ln["qty"]))
    a["订单行次"] += 1
    a["客户数"].add(order_to_cust.get(ln["order_id"]))
    a["SKU数"].add(ln["sku_id"])
category_stat = [
    {"品类": k, "行金额": round(v["行金额"], 2), "销量": v["销量"], "订单行次": v["订单行次"],
     "成交客户数": len(v["客户数"]), "SKU数": len(v["SKU数"])}
    for k, v in sorted(cat_agg.items(), key=lambda kv: -kv[1]["行金额"])
]

# TOP 榜
top_amount = sorted(valid_records, key=lambda r: (-r["amt_valid"], -r["n_valid"]))[:20]
top_freq = sorted(valid_records, key=lambda r: (-r["n_valid"], -r["amt_valid"]))[:20]


def slim(r):
    return {
        "cust_id": r["cust_id"], "暂定名称": r["name"], "渠道": r["channel"],
        "省份": r["province"], "城市": r["city"], "有效订单数": r["n_valid"],
        "有效金额": r["amt_valid"], "首单日期": r["first_date"], "最近成交日期": r["last_date"],
        "采购间隔天数": r["interval"], "采购SKU数": r["sku_cnt"], "复购次数": r["repurchase_times"],
        "活跃状态": r["active"], "候选分层": r["tier"], "分层依据": r["tier_basis"],
        "数据可信度": r["credibility"],
    }


# 重点客户：金额 TOP20 ∪ 频次 TOP20（去重）
key_ids = [r["cust_id"] for r in top_amount] + [r["cust_id"] for r in top_freq]
key_ids = list(dict.fromkeys(key_ids))


def growth_clue(r):
    """规则派生的增长线索（仅线索；正式行动计划由 03杨炒饼 出）。"""
    clues, risks, actions = [], [], []
    if r["repurchase"] and r["active"] == "近期成交" and r["amt_valid"] >= 30000:
        clues.append("高价值且持续复购，具备深耕基础")
        actions.append("先补主体核验，再由策略岗出深耕与关联品类方案")
    elif r["repurchase"] and r["active"] == "沉默":
        clues.append("历史复购后转沉默，存在唤醒空间")
        actions.append("核验主体与联系方式后，由策略岗评估复购维护/唤醒节奏")
    elif r["repurchase"]:
        clues.append("已有复购记录，可做复购维护")
        actions.append("维持供应稳定，关注下一次成交窗口")
    elif r["n_valid"] == 1 and r["amt_valid"] >= 10000:
        clues.append("单次大额成交，待观察二次复购")
        actions.append("留痕首单需求，策略岗判断是否做二次触达线索")
    else:
        clues.append("单次小额成交，需求线索有限")
        actions.append("列入观察，待需求证据补充后再定级")

    if r["is_masked"]:
        risks.append("掩码电话，直接触达不可达")
    if r["is_placeholder_phone"] or r["is_anomaly_name"]:
        risks.append("联系人键异常，身份不可靠")
    if r["is_unit"]:
        risks.append("单位/部队抬头主体未核验，不得按单位名直接建档")
    risks.append("联系人≠主体，主体归属待核验")
    return "；".join(clues), "；".join(risks), "；".join(actions)


key_customers = []
for cid in key_ids:
    r = records[cid]
    clue, risk, action = growth_clue(r)
    names = r["sku_names"][:8]
    sku_desc = ("、".join(names) + f" 等{r['sku_cnt']}种") if r["sku_cnt"] > 8 else ("、".join(names) if names else "无订单明细（JW 无明细接口）")
    key_customers.append({
        "cust_id": cid, "暂定名称": r["name"], "渠道": r["channel"],
        "成交金额": r["amt_valid"], "订单数": r["n_valid"], "最近成交日期": r["last_date"],
        "采购商品": sku_desc, "客户状态": r["active"], "增长机会线索": clue,
        "风险": risk, "建议行动方向": action,
        "证据来源": "fact_order.csv;fact_order_line.csv;dim_customer.csv;dim_sku.csv",
        "待核验事项": "；".join(r["pending"]),
    })

tier_counts = collections.Counter(r["tier"] for r in records.values())
quality = {
    "掩码电话联系人": len(MASKED),
    "异常姓名(泛称/单字/纯数字)": len(ANOMALY_NAME),
    "单位抬头联系人": len(UNIT_CONTACT),
    "占位电话1": sum(1 for r in records.values() if r["is_placeholder_phone"]),
    "城市解析异常": len(CITY_ANOMALY),
    "姓名夹带备注": len(REMARK_NAME),
    "仅取消单联系人": len(records) - len(valid_records),
}

stat = {
    "meta": {
        "基准日": BASELINE.isoformat(),
        "生成岗位": "02杨炒粉·客户研究员",
        "口径": "有效口径剔已取消；cust_id 为联系人归并键，非成交主体；分层为候选建议",
        "数据期间": "2024-03-26 ~ 2026-11-27（1 条有效单无日期）",
    },
    "anchors": anchors,
    "channel_split": channel_split,
    "amount_band": amount_band_stat,
    "freq_band": freq_band_stat,
    "sku_breadth_band": sku_band_stat,
    "province_top": province_top,
    "first_year": first_year_stat,
    "recent_window": recent_window_stat,
    "silent_top": [slim(records[r["cust_id"]]) for r in silent_top],
    "repurchase": repurchase_stat,
    "silence": silent_stat,
    "category": category_stat,
    "tier_counts": dict(tier_counts),
    "quality": quality,
    "top_amount": [slim(records[r["cust_id"]]) for r in top_amount],
    "top_freq": [slim(records[r["cust_id"]]) for r in top_freq],
    "key_customers": key_customers,
}

# ---------------------------------------------------------------- 写 C 表
os.makedirs(OUT_02, exist_ok=True)
c_csv = os.path.join(OUT_02, "C_客户分层候选表.csv")
with io.open(c_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(C_CSV_HEADER)
    for r in sorted(records.values(), key=lambda x: (-x["amt_valid"], x["cust_id"])):
        w.writerow([
            r["cust_id"], r["name"], r["channel"], r["province"], r["city"],
            r["n_valid"], f"{r['amt_valid']:.2f}", r["first_date"], r["last_date"],
            r["interval"] if r["interval"] != "" else "", r["sku_cnt"],
            r["repurchase_times"], r["active"], r["tier"], r["tier_basis"],
            r["credibility"], "；".join(r["pending"]),
            "fact_order.csv;fact_order_line.csv;dim_customer.csv;dim_sku.csv",
        ])

# ---------------------------------------------------------------- 写 JSON
os.makedirs(OUT_07, exist_ok=True)
json_path = os.path.join(OUT_07, "v22_customer_stat.json")
with io.open(json_path, "w", encoding="utf-8") as f:
    json.dump(stat, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- 控制台对账
print("=== 锚点对账 ===")
for k, v in anchors.items():
    print(f"{k}: {v}")
print("渠道拆分:", channel_split)
print("分层计数:", dict(tier_counts))
print("重点客户条数:", len(key_customers))
print("C 表行数(含表头):", len(records) + 1)
print("JSON:", json_path)
print("CSV:", c_csv)
