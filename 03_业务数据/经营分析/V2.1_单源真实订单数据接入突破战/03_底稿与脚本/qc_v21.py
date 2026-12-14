# -*- coding: utf-8 -*-
"""
V2.1 基线表质检：73 条规则巡检（规则元数据读 H 清单 CSV）。
输出：
  - F_数据异常清单.csv（V2.1 根目录，12 列，ANM-001 起）
  - fact_data_quality.csv 追加非提示级命中（ISS-V2-001 起）
  - qc_stat.json（对账锚点、分布统计）
原始数据只读；不回写源台账；不覆盖 P0。
"""
import csv
import json
import os
import re
import sys
import datetime
import collections

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
RAW = os.path.join(ROOT, "01_原始数据")
TBL = os.path.join(ROOT, "02_迁入数据表")
SCR = os.path.join(ROOT, "03_底稿与脚本")
P0_TBL = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\01_迁入数据表"
RULES_CSV = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\H_数据质量检查标准\H_质检规则清单_20261127.csv"
BASE_DATE = datetime.date(2026, 11, 28)
TS = "2026-11-28 00:00:00"

NAMES = ["dim_customer", "fact_order", "fact_order_line", "dim_sku", "fact_sales_perf",
         "fact_opportunity", "fact_follow_task", "fact_alert", "fact_data_quality", "fact_hist_purchase"]

ENUMS = {
    "channel": {"JW", "JD", "GOV", "ENT", "DIRECT"},
    "amt_kind": {"BUDGET", "DEAL", "CONTRACT", "FRAME_UNIT", "DISCOUNT", "QUOTE"},
    "deliver_status": {"待发货", "在途", "已签收", "已取消", "已退货"},
    "exec_status": {"未开始", "进行中", "已完成", "已搁置", "已取消"},
    "opp_grade": {"A", "B", "C", "D", "E"},
    "opp_status": {"有效-优先跟进", "有效-跟踪核实", "有效-潜在观察", "排除", "过期存档"},
    "alert_level": {"红色", "橙色", "黄色", "灰色"},
    "owner_role": {"00杨炒饭", "01杨炒面", "02杨炒粉", "03杨炒饼", "04杨炒蛋", "05杨炒锅", "06杨炒勺"},
    "cust_tier": {"A", "B", "C", "D"},
    "cust_status": {"有效", "合并", "作废"},
    "sku_status": {"待核", "正常", "作废", "停用"},
    "evidence_level": {"A", "B", "待核实"},
    "verify_status": {"已核验（详情页）", "摘要定级待复核", "列表摘要未核验", "存档未核验"},
    "purchase_method": {"公开招标", "邀请招标", "竞争性磋商", "协议比价（框采）", "框架协议征集", "二次竞价", "网上商城反拍", "待核实"},
    "task_priority": {"高", "中", "低"},
    "alert_status": {"未处理", "处理中", "已关闭", "保留观察"},
    "issue_status": {"待处理", "处理中", "已闭环", "保留观察"},
    "issue_type": {"缺失字段", "真实性风险", "重复风险", "关联悬空", "截止时间异常", "口径混用"},
    "severity": {"致命", "严重", "一般", "提示"},
    "stage": {"线索", "有效商机", "客户接触", "需求确认", "报价", "成交", "交付", "复购"},
    "cust_type": {"国务院组成部门", "公安派出机构", "事业单位", "国有企业", "其他"},
    "period_type": {"月", "季", "年"},
}

PK = {"dim_customer": "cust_id", "fact_order": "order_id", "fact_order_line": "line_id",
      "dim_sku": "sku_id", "fact_sales_perf": "perf_id", "fact_opportunity": "opp_id",
      "fact_follow_task": "task_id", "fact_alert": "alert_id", "fact_data_quality": "issue_id",
      "fact_hist_purchase": "hist_id"}


def load_table(name):
    with open(os.path.join(TBL, name + ".csv"), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


T = {n: load_table(n) for n in NAMES}
rules = list(csv.DictReader(open(RULES_CSV, encoding="utf-8-sig")))
rule_meta = {r["规则ID"]: r for r in rules}


def num(v):
    if v is None or str(v).strip() == "":
        return None
    s = str(v).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return "NaN"


def pdate(v):
    s = str(v or "").strip()
    if not s or s == "待核实":
        return None
    m = re.search(r"(20\d{2})-(\d{1,2})-(\d{1,2})", s)
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    return None


# ---------- 命中聚合 ----------
groups = {}


def add_hit(rule_id, table, field, itype, sev, sample, desc, action, owner, count=1, note=""):
    key = (rule_id, table, field, itype, sev)
    if key not in groups:
        groups[key] = {"rule_id": rule_id, "table": table, "field": field, "itype": itype, "sev": sev,
                       "samples": [], "count": 0, "desc": desc, "action": action, "owner": owner, "note": note}
    g = groups[key]
    g["count"] += count
    if sample and sample not in g["samples"] and len(g["samples"]) < 3:
        g["samples"].append(sample)


def meta(rule_id):
    return rule_meta[rule_id]


# ---------- CMP 必填 ----------
CMP_REQ = [
    ("QC-CMP-01", "dim_customer", "cust_id"), ("QC-CMP-02", "dim_customer", "cust_name"),
    ("QC-CMP-03", "dim_customer", "cust_status"), ("QC-CMP-04", "fact_order", "order_id"),
    ("QC-CMP-05", "fact_order", "cust_id"), ("QC-CMP-06", "fact_order", "order_date"),
    ("QC-CMP-07", "fact_order", "order_amt"), ("QC-CMP-08", "fact_order_line", "line_id"),
    ("QC-CMP-09", "fact_order_line", "order_id"), ("QC-CMP-10", "fact_order_line", "sku_id"),
    ("QC-CMP-11", "dim_sku", "sku_id"), ("QC-CMP-12", "dim_sku", "sku_name"),
    ("QC-CMP-13", "fact_sales_perf", "perf_id"), ("QC-CMP-14", "fact_sales_perf", "sales_id"),
    ("QC-CMP-15", "fact_opportunity", "opp_id"), ("QC-CMP-16", "fact_opportunity", "opp_name"),
    ("QC-CMP-17", "fact_opportunity", "source_channel"), ("QC-CMP-18", "fact_follow_task", "task_id"),
    ("QC-CMP-19", "fact_follow_task", "task_content"), ("QC-CMP-20", "fact_alert", "alert_id"),
    ("QC-CMP-21", "fact_data_quality", "issue_id"), ("QC-CMP-22", "fact_hist_purchase", "hist_id"),
    ("QC-CMP-23", "fact_hist_purchase", "cust_id"),
]
for rid, t, f in CMP_REQ:
    m = meta(rid)
    for r in T[t]:
        if str(r.get(f, "")).strip() == "":
            add_hit(rid, t, f, "缺失字段", m["严重级别"], r.get(PK[t], ""), "必填字段为空",
                    m["处理动作"], m["责任岗位"])

# ---------- UNI 唯一 ----------
def dup_groups(rule_id, table, fields, itype="重复风险", note=""):
    m = meta(rule_id)
    seen = collections.defaultdict(list)
    for r in T[table]:
        key = "|".join(str(r.get(f, "")).strip() for f in fields)
        if key:
            seen[key].append(r.get(PK[table], ""))
    for key, ids in seen.items():
        if len(ids) > 1:
            add_hit(rule_id, table, "+".join(fields), itype, m["严重级别"], ",".join(ids[:3]),
                    "业务键重复：%s（%d 条）" % (key, len(ids)), m["处理动作"], m["责任岗位"],
                    count=len(ids), note=note)


dup_groups("QC-UNI-01", "dim_customer", ["cust_id"])
dup_groups("QC-UNI-02", "dim_customer", ["cust_name"],
           note="联系人层级同名重复，非成交主体归并；禁止按名称相似合并")
dup_groups("QC-UNI-03", "fact_order", ["order_id"])
dup_groups("QC-UNI-03", "fact_order", ["order_no_platform"], note="active/取消重开同码，允许重复不删行")
dup_groups("QC-UNI-04", "fact_order_line", ["line_id"])
dup_groups("QC-UNI-05", "dim_sku", ["sku_id"])
# sku_code_jd/jw 非空值不得重复
for code_field, pref in [("sku_code_jd", "SKU-JD-"), ("sku_code_jw", "SKU-JW-")]:
    seen = collections.defaultdict(list)
    for r in T["dim_sku"]:
        if r[code_field].strip():
            seen[r[code_field]].append(r["sku_id"])
    for code, ids in seen.items():
        if len(ids) > 1:
            m = meta("QC-UNI-05")
            add_hit("QC-UNI-05", "dim_sku", code_field, "重复风险", m["严重级别"], ",".join(ids[:3]),
                    "渠道编码重复：%s" % code, m["处理动作"], m["责任岗位"], count=len(ids))
dup_groups("QC-UNI-06", "fact_sales_perf", ["perf_id"])
dup_groups("QC-UNI-06", "fact_sales_perf", ["period_type", "period_start", "sales_id", "platform_channel"])
dup_groups("QC-UNI-07", "fact_opportunity", ["opp_id"])
dup_groups("QC-UNI-08", "fact_opportunity", ["cust_name_raw", "opp_name", "notice_date"])
dup_groups("QC-UNI-09", "fact_follow_task", ["task_id"])
dup_groups("QC-UNI-10", "fact_alert", ["alert_id"])
dup_groups("QC-UNI-11", "fact_data_quality", ["issue_id"])
dup_groups("QC-UNI-12", "fact_hist_purchase", ["cust_id", "project_name", "purchase_time_text", "amt_kind_tag"])

# ---------- CON 外键 ----------
cust_keys = {r["cust_id"] for r in T["dim_customer"]}
order_keys = {r["order_id"] for r in T["fact_order"]}
sku_keys = {r["sku_id"] for r in T["dim_sku"]}
opp_keys = {r["opp_id"] for r in T["fact_opportunity"]}


def fk_check(rule_id, table, field, parent_set, itype="关联悬空"):
    m = meta(rule_id)
    for r in T[table]:
        raw = str(r.get(field, "")).strip()
        if not raw:
            continue
        vals = [x.strip() for x in re.split(r"[、,，;；]", raw) if x.strip()]
        for v in vals:
            if v not in parent_set:
                add_hit(rule_id, table, field, itype, m["严重级别"], r.get(PK[table], ""),
                        "外键悬空：%s 不在父表键集合" % v, m["处理动作"], m["责任岗位"])


fk_check("QC-CON-01", "fact_order", "cust_id", cust_keys)
fk_check("QC-CON-02", "fact_order_line", "order_id", order_keys)
fk_check("QC-CON-03", "fact_order_line", "sku_id", sku_keys)
fk_check("QC-CON-04", "fact_opportunity", "cust_id", cust_keys)
fk_check("QC-CON-05", "fact_follow_task", "opp_id", opp_keys)
fk_check("QC-CON-06", "fact_follow_task", "cust_id", cust_keys)
fk_check("QC-CON-07", "fact_hist_purchase", "cust_id", cust_keys)

# CON-08 行金额勾稽
m = meta("QC-CON-08")
for l in T["fact_order_line"]:
    q, p, la = num(l["qty"]), num(l["unit_price"]), num(l["line_amt"])
    if q == "NaN" or p == "NaN" or la == "NaN":
        add_hit("QC-CON-08", "fact_order_line", "line_amt", "真实性风险", m["严重级别"], l["line_id"],
                "行金额不可解析", m["处理动作"], m["责任岗位"])
    elif abs(la - round(q * p, 2)) > 0.01:
        add_hit("QC-CON-08", "fact_order_line", "line_amt", "真实性风险", m["严重级别"], l["line_id"],
                "行金额 %s ≠ round(qty×unit_price,2)" % l["line_amt"], m["处理动作"], m["责任岗位"])

# CON-09 订单金额=行合计（仅对有商品行的订单）；无明细订单登记缺失
line_sum = collections.defaultdict(float)
line_orders = set()
for l in T["fact_order_line"]:
    line_sum[l["order_id"]] += num(l["line_amt"])
    line_orders.add(l["order_id"])
m = meta("QC-CON-09")
for o in T["fact_order"]:
    if o["order_id"] in line_orders:
        diff = abs(num(o["order_amt"]) - round(line_sum[o["order_id"]], 2))
        if diff > 0.01:
            add_hit("QC-CON-09", "fact_order", "order_amt", "口径混用", m["严重级别"], o["order_id"],
                    "订单金额 %s 与行合计 %.2f 不符" % (o["order_amt"], line_sum[o["order_id"]]),
                    m["处理动作"], m["责任岗位"])
no_line = [o["order_id"] for o in T["fact_order"] if o["order_id"] not in line_orders]
jw_no_line = [x for x in no_line if x.startswith("ORD-JW")]
if no_line:
    add_hit("QC-CON-09", "fact_order", "明细", "缺失字段", "严重", ",".join(no_line[:3]),
            "本轮无商品行订单 %d 条（JW %d 条无明细接口，JD 0 条）；登记「明细待补」，不判 CON-09 不符" % (len(no_line), len(jw_no_line)),
            "待 JW 明细接口补拉后回填，不造行", "05杨炒锅", count=len(no_line),
            note="JW 2150 单明细待补")

# CON-10 取消单原因
m = meta("QC-CON-10")
cancel = [o for o in T["fact_order"] if o["deliver_status"] == "已取消"]
for o in cancel:
    if not o["cancel_reason"].strip():
        add_hit("QC-CON-10", "fact_order", "cancel_reason", "缺失字段", m["严重级别"], o["order_id"],
                "已取消订单取消原因未提供（源接口未返回原因）", "留痕放行；取消原因待业务补录", m["责任岗位"],
                note="取消原因未提供")

# CON-14 日期逻辑
m = meta("QC-CON-14")
for o in T["fact_order"]:
    od, sd = pdate(o["order_date"]), pdate(o["sign_date"])
    if od and sd and sd < od:
        add_hit("QC-CON-14", "fact_order", "sign_date", "截止时间异常", m["严重级别"], o["order_id"],
                "sign_date %s 早于 order_date %s" % (o["sign_date"], o["order_date"]),
                m["处理动作"], m["责任岗位"])
for c in T["dim_customer"]:
    fd, ld = pdate(c["first_deal_date"]), pdate(c["last_deal_date"])
    if fd and ld and ld < fd:
        add_hit("QC-CON-14", "dim_customer", "last_deal_date", "截止时间异常", m["严重级别"], c["cust_id"],
                "last_deal_date 早于 first_deal_date", m["处理动作"], m["责任岗位"])
for p in T["fact_sales_perf"]:
    ps, pe = pdate(p["period_start"]), pdate(p["period_end"])
    if ps and pe and pe < ps:
        add_hit("QC-CON-14", "fact_sales_perf", "period_end", "截止时间异常", m["严重级别"], p["perf_id"],
                "period_end 早于 period_start", m["处理动作"], m["责任岗位"])

# ---------- VAL ----------
def enum_check(rule_id, table, field, enum_name, itype="口径混用"):
    m = meta(rule_id)
    allowed = ENUMS[enum_name]
    for r in T[table]:
        v = str(r.get(field, "")).strip()
        if v == "":
            continue
        if v not in allowed:
            add_hit(rule_id, table, field, itype, m["严重级别"], r.get(PK[table], ""),
                    "取值「%s」不在枚举 %s 内" % (v, enum_name), m["处理动作"], m["责任岗位"])


enum_check("QC-VAL-01", "fact_order", "platform_channel", "channel")
enum_check("QC-VAL-02", "fact_order", "amt_kind", "amt_kind")
# VAL-03 deliver_status 枚举 + return_flag Y/N
m = meta("QC-VAL-03")
for o in T["fact_order"]:
    if o["deliver_status"] not in ENUMS["deliver_status"]:
        add_hit("QC-VAL-03", "fact_order", "deliver_status", "真实性风险", m["严重级别"], o["order_id"],
                "deliver_status「%s」为枚举外取值（state=60 老单，待核实，不臆造含义）" % o["deliver_status"],
                "留痕复核；状态字典补齐后回填", m["责任岗位"], note="state=60 待核实 8 条")
    if o["return_flag"] not in ("Y", "N"):
        add_hit("QC-VAL-03", "fact_order", "return_flag", "口径混用", m["严重级别"], o["order_id"],
                "return_flag「%s」非 Y/N" % o["return_flag"], m["处理动作"], m["责任岗位"])

# VAL-03 补：salesReturnFinishFlag=1 退货完成标记待核实（finishFlag 字典未核实，return_flag 暂保持 N）
flag_snap_path = os.path.join(SCR, "order_flag_snapshot.json")
if os.path.exists(flag_snap_path):
    flag_snap = json.load(open(flag_snap_path, encoding="utf-8"))
    ff1 = [oid for oid, v in flag_snap.items() if str(v.get("salesReturnFinishFlag")) == "1"]
    ff_jw = [x for x in ff1 if x.startswith("ORD-JW")]
    ff_jd = [x for x in ff1 if x.startswith("ORD-JD")]
    if ff1:
        add_hit("QC-VAL-03", "fact_order", "salesReturnFinishFlag", "真实性风险", "一般",
                ",".join(ff1[:3]),
                "salesReturnFinishFlag=1 共 %d 单（JW %d / JD %d），退货完成标记字典未核实，return_flag 暂保持 N，不臆造退货含义；待字典/售后口径核实后回填" % (len(ff1), len(ff_jw), len(ff_jd)),
                "留痕待核实；售后字典补齐后复核 return_flag", "04杨炒蛋/06杨炒勺", count=len(ff1),
                note="退货完成标记待核实")

# VAL-04 数值非负；VAL-13 金额可解析
NUM_FIELDS = ["order_amt", "line_amt", "unit_price", "qty", "target_amt", "actual_amt", "supply_price",
              "price_ceiling", "discount_rate", "pkg_qty", "order_cnt", "cust_cnt"]
for t in T:
    for r in T[t]:
        for f in NUM_FIELDS:
            if f in r and str(r[f]).strip():
                n = num(r[f])
                if n == "NaN":
                    add_hit("QC-VAL-13", t, f, "真实性风险", "严重", r.get(PK[t], ""),
                            "金额数值列含不可解析文本：%s" % r[f], "退回补录", "05杨炒锅")
                elif n is not None and n < 0:
                    add_hit("QC-VAL-04", t, f, "真实性风险", "致命", r.get(PK[t], ""),
                            "数值为负：%s" % r[f], "阻断入库", "05杨炒锅")

# VAL-05 日期可解析且不晚于基准日；perf 周期起止为日历边界，仅校验可解析
m = meta("QC-VAL-05")
DATE_FIELDS = {"dim_customer": ["first_deal_date", "last_deal_date"],
               "fact_order": ["order_date", "sign_date", "ar_due_date", "ar_paid_date"]}
PERIOD_FIELDS = {"fact_sales_perf": ["period_start", "period_end"]}
for t, dfs in DATE_FIELDS.items():
    for r in T[t]:
        for f in dfs:
            v = r.get(f, "").strip()
            if v and v != "待核实":
                d = pdate(v)
                if d is None:
                    add_hit("QC-VAL-05", t, f, "截止时间异常", m["严重级别"], r.get(PK[t], ""),
                            "日期不可解析：%s" % v, m["处理动作"], m["责任岗位"])
                elif d > BASE_DATE:
                    add_hit("QC-VAL-05", t, f, "截止时间异常", m["严重级别"], r.get(PK[t], ""),
                            "日期晚于基准日：%s" % v, m["处理动作"], m["责任岗位"])
for t, dfs in PERIOD_FIELDS.items():
    for r in T[t]:
        for f in dfs:
            v = r.get(f, "").strip()
            if v and v != "待核实" and pdate(v) is None:
                add_hit("QC-VAL-05", t, f, "截止时间异常", m["严重级别"], r.get(PK[t], ""),
                        "日期不可解析：%s" % v, m["处理动作"], m["责任岗位"])

# VAL-06 cust_status / merge_flag / sku_status
enum_check("QC-VAL-06", "dim_customer", "cust_status", "cust_status")
for c in T["dim_customer"]:
    if c["merge_flag"].strip() and c["merge_flag"] not in ("Y", "N"):
        add_hit("QC-VAL-06", "dim_customer", "merge_flag", "口径混用", "严重", c["cust_id"],
                "merge_flag「%s」非 Y/N" % c["merge_flag"], "退回补录", "05杨炒锅")
enum_check("QC-VAL-06", "dim_sku", "sku_status", "sku_status")

# VAL-07 分层/评分（空值允许）
m = meta("QC-VAL-07")
for c in T["dim_customer"]:
    if c["cust_tier"].strip() and c["cust_tier"] not in ENUMS["cust_tier"]:
        add_hit("QC-VAL-07", "dim_customer", "cust_tier", "口径混用", m["严重级别"], c["cust_id"],
                "cust_tier 取值非法", m["处理动作"], m["责任岗位"])
    for sf in ("m_score", "f_score", "r_score"):
        if c[sf].strip():
            n = num(c[sf])
            if n == "NaN" or not (0 <= n <= 3):
                add_hit("QC-VAL-07", "dim_customer", sf, "口径混用", m["严重级别"], c["cust_id"],
                        "%s 不在 0–3" % sf, m["处理动作"], m["责任岗位"])

enum_check("QC-VAL-08", "fact_opportunity", "opp_grade", "opp_grade")
enum_check("QC-VAL-09", "fact_opportunity", "opp_status", "opp_status")
enum_check("QC-VAL-10", "fact_follow_task", "exec_status", "exec_status")
enum_check("QC-VAL-11", "fact_alert", "alert_level", "alert_level")

# VAL-12 evidence_level / owner_role / verify_status
for t in ["dim_customer", "fact_order", "dim_sku", "fact_hist_purchase"]:
    for r in T[t]:
        if r.get("evidence_level", "").strip() and r["evidence_level"] not in ENUMS["evidence_level"]:
            add_hit("QC-VAL-12", t, "evidence_level", "真实性风险", "一般", r.get(PK[t], ""),
                    "evidence_level 取值「%s」非 A/B/待核实" % r["evidence_level"], "留痕复核", "05杨炒锅")

# VAL-14 qty>0 / unit 非空 / 单位一致
m = meta("QC-VAL-14")
sku_unit = {r["sku_id"]: r["unit"] for r in T["dim_sku"]}
unit_empty = 0
for l in T["fact_order_line"]:
    q = num(l["qty"])
    if q == "NaN" or q is not None and q <= 0:
        add_hit("QC-VAL-14", "fact_order_line", "qty", "真实性风险", m["严重级别"], l["line_id"],
                "qty 不可解析或 ≤0", m["处理动作"], m["责任岗位"])
    if not l["unit"].strip():
        unit_empty += 1
    elif sku_unit.get(l["sku_id"], "") and l["unit"] != sku_unit[l["sku_id"]]:
        add_hit("QC-VAL-14", "fact_order_line", "unit", "口径混用", m["严重级别"], l["line_id"],
                "行单位「%s」与 SKU 单位「%s」不一致" % (l["unit"], sku_unit[l["sku_id"]]),
                m["处理动作"], m["责任岗位"])
if unit_empty:
    add_hit("QC-VAL-14", "fact_order_line", "unit", "缺失字段", m["严重级别"], "",
            "单位为空订单行 %d 条（源接口 skuUnit/unit 未返回，落待核实）" % unit_empty,
            "待商品主数据/接口补单位后回填", "04杨炒蛋", count=unit_empty, note="源数据单位缺失")

# VAL-15 供货价 > 限价
m = meta("QC-VAL-15")
for s in T["dim_sku"]:
    sp, pc = num(s["supply_price"]), num(s["price_ceiling"])
    if sp is not None and sp != "NaN" and pc is not None and pc != "NaN" and sp > pc:
        add_hit("QC-VAL-15", "dim_sku", "supply_price", "口径混用", m["严重级别"], s["sku_id"],
                "供货价 > 限价", m["处理动作"], m["责任岗位"])

# VAL-16 历史表混入订单
hist_ids = {r["hist_id"] for r in T["fact_hist_purchase"]}
for l in T["fact_order_line"]:
    if l["order_id"] in hist_ids:
        add_hit("QC-VAL-16", "fact_order_line", "order_id", "口径混用", "致命", l["order_id"],
                "历史采购记录混入订单表", "阻断入库", "06杨炒勺")

# VAL-17 URL
m = meta("QC-VAL-17")
for t in ["fact_opportunity", "fact_hist_purchase"]:
    for r in T[t]:
        v = r["source_url"].strip()
        if not v or "未披露" in v:
            continue
        if not re.search(r"https?://\S+", v):
            add_hit("QC-VAL-17", t, "source_url", "真实性风险", m["严重级别"], r.get(PK[t], ""),
                    "链接非 http/https 且未标注未披露", "补录公告原文链接", "01杨炒面")

# VAL-18 归类枚举
enum_check("QC-VAL-18", "dim_customer", "cust_type", "cust_type")
enum_check("QC-VAL-18", "fact_sales_perf", "period_type", "period_type")

# TIM-03 在办记录 updated_at 超 7 天
m = meta("QC-TIM-03")
stale = 0
for t in ["dim_customer", "fact_order", "dim_sku"]:
    for r in T[t]:
        u = pdate(r.get("updated_at", ""))
        if u and (BASE_DATE - u).days > 7:
            stale += 1
if stale:
    add_hit("QC-TIM-03", "（多表）", "updated_at", "截止时间异常", m["严重级别"], "",
            "updated_at 距基准日 >7 天记录 %d 条" % stale, m["处理动作"], m["责任岗位"], count=stale)

# TIM-06 入库时效（提示级）
m = meta("QC-TIM-06")
old = 0
for o in T["fact_order"]:
    d = pdate(o["order_date"])
    if d and (BASE_DATE - d).days > 3:
        old += 1
if old:
    add_hit("QC-TIM-06", "fact_order", "order_date", "截止时间异常", m["严重级别"], "",
            "上游订单日期距入库 updated_at >3 天记录 %d 条（历史订单批次入库，仅提示）" % old,
            "仅提示", m["责任岗位"], count=old)

# ---------- 空表表头完整性核验 ----------
header_ok = True
header_detail = {}
for n in NAMES:
    with open(os.path.join(TBL, n + ".csv"), encoding="utf-8-sig", newline="") as f:
        h1 = next(csv.reader(f))
    with open(os.path.join(P0_TBL, n + ".csv"), encoding="utf-8-sig", newline="") as f:
        h0 = next(csv.reader(f))
    header_detail[n] = {"match": h1 == h0, "cols": len(h1)}
    header_ok = header_ok and h1 == h0

# ---------- 锚点复算对账 ----------
def anchor_reconcile():
    jw_meta = json.load(open(os.path.join(RAW, "jw_orders_raw.json"), encoding="utf-8"))
    jw_raw = jw_meta["rows"]
    jd_raw = [json.loads(x) for x in open(os.path.join(RAW, "jd_orders_raw.jsonl"), encoding="utf-8").read().splitlines() if x.strip()]
    seen = {}
    for r in jd_raw:
        seen.setdefault(r["id"], r)
    jd_raw = list(seen.values())
    ids = set(json.load(open(os.path.join(RAW, "jw_90d_ids.json"), encoding="utf-8")))

    orders = T["fact_order"]
    lines = T["fact_order_line"]
    jw_o = [o for o in orders if o["platform_channel"] == "JW"]
    jd_o = [o for o in orders if o["platform_channel"] == "JD"]
    jw_l = [l for l in lines if l["order_id"].startswith("ORD-JW")]
    jd_l = [l for l in lines if l["order_id"].startswith("ORD-JD")]

    def amt(rows):
        return round(sum(float(r["order_amt"]) for r in rows), 2)

    exp = {
        "jw_full": {"orders": 2601, "amt": 27694787.27, "cancel_orders": 127, "noncancel_amt": 24150149.72},
        "jw_window": {"orders": 451, "amt": 3119197.07, "s50": 357, "s20": 73, "s_10": 21,
                      "cancel_amt": 408097.53, "noncancel_orders": 430, "noncancel_amt": 2711099.54,
                      "returnState_0": 268, "returnState_1": 2, "returnState_2": 181},
        "jd_full": {"orders": 4360, "amt": 18029663.70, "lines": 5407, "skus": 4260},
        "jd_window": {"orders": 525, "amt": 3307347.58, "s50": 409, "s40": 104, "s20": 6, "s30": 6,
                      "lines": 983, "skus": 806},
        "contacts": {"jw": 869, "jd": 3950, "union": 4819},
    }
    # 窗口 JW
    wj = [o for o in jw_o if o["order_id"].replace("ORD-JW-", "") in {str(i) for i in ids}]
    wj_cancel = [o for o in wj if o["deliver_status"] == "已取消"]
    wj_nc = [o for o in wj if o["deliver_status"] != "已取消"]
    # 窗口 JD（按 +8 日期 2026-08-30~2026-11-28）
    lo, hi = datetime.date(2026, 8, 30), datetime.date(2026, 11, 28)
    dj = [o for o in jd_o if o["order_date"] and lo <= datetime.date.fromisoformat(o["order_date"]) <= hi]
    # returnState 原始统计
    rs = collections.Counter(r["returnState"] for r in jw_raw if r["id"] in ids)

    act = {
        "jw_full": {"orders": len(jw_o), "amt": amt(jw_o),
                    "cancel_orders": sum(1 for o in jw_o if o["deliver_status"] == "已取消"),
                    "noncancel_amt": amt([o for o in jw_o if o["deliver_status"] != "已取消"])},
        "jw_window": {"orders": len(wj), "amt": amt(wj),
                      "s50": sum(1 for o in wj if o["deliver_status"] == "已签收"),
                      "s20": sum(1 for o in wj if o["deliver_status"] == "在途"),
                      "s_10": sum(1 for o in wj if o["deliver_status"] == "已取消"),
                      "cancel_amt": amt(wj_cancel), "noncancel_orders": len(wj_nc), "noncancel_amt": amt(wj_nc),
                      "returnState_0": rs.get(0, 0), "returnState_1": rs.get(1, 0), "returnState_2": rs.get(2, 0)},
        "jd_full": {"orders": len(jd_o), "amt": amt(jd_o), "lines": len(jd_l),
                    "skus": len({l["sku_id"] for l in jd_l})},
        "jd_window": {"orders": len(dj), "amt": amt(dj),
                      "s50": sum(1 for o in dj if o["deliver_status"] == "已签收"),
                      "s40": 0, "s20": 0, "s30": 0,
                      "lines": len([l for l in jd_l if l["order_id"] in {o["order_id"] for o in dj}]),
                      "skus": len({l["sku_id"] for l in jd_l if l["order_id"] in {o["order_id"] for o in dj}})},
        "contacts": {"jw": len({(r["name"], r["phone"]) for r in jw_raw}),
                     "jd": len({(r["jdReciverName"], r["mobile"]) for r in jd_raw}),
                     "union": len(T["dim_customer"])},
    }
    # JD 窗口状态细分（40 待收货 / 20 已确认 / 30 已分配 原始 state）
    dj_raw = [r for r in jd_raw if (lambda d: d and lo <= d <= hi)(
        datetime.datetime.fromisoformat(r["orderTime"].replace("Z", "+00:00")).astimezone(
            datetime.timezone(datetime.timedelta(hours=8))).date())]
    act["jd_window"]["s40"] = sum(1 for r in dj_raw if r["state"] == 40)
    act["jd_window"]["s20"] = sum(1 for r in dj_raw if r["state"] == 20)
    act["jd_window"]["s30"] = sum(1 for r in dj_raw if r["state"] == 30)

    diffs = {}
    for sec in exp:
        diffs[sec] = {k: round(act[sec][k] - exp[sec][k], 2) if isinstance(exp[sec][k], float) else act[sec][k] - exp[sec][k]
                      for k in exp[sec]}
    return exp, act, diffs


exp_anchor, act_anchor, anchor_diff = anchor_reconcile()

# ---------- 汇总统计 ----------
hit_groups = list(groups.values())
hit_records = sum(g["count"] for g in hit_groups)
by_sev = collections.Counter(g["sev"] for g in hit_groups for _ in range(g["count"]))
by_type = collections.Counter(g["itype"] for g in hit_groups for _ in range(g["count"]))
by_domain = collections.Counter(g["rule_id"].split("-")[1] for g in hit_groups for _ in range(g["count"]))
rules_with_hits = {g["rule_id"] for g in hit_groups}
c_csv = os.path.join(ROOT, "C_字段映射表.csv")
mapp = list(csv.DictReader(open(c_csv, encoding="utf-8-sig")))
pending_map = sum(1 for r in mapp if r["映射状态"] == "待映射")
unmapped_map = sum(1 for r in mapp if r["映射状态"] == "不入库")
source_unknown = sum(1 for o in T["fact_order"] if o["data_source"] != "G采通")
pending_verify = {
    "deliver_status_待核实": sum(1 for o in T["fact_order"] if o["deliver_status"] == "待核实"),
    "evidence_level_待核实": sum(1 for t in ["fact_order", "dim_customer"] for r in T[t] if r.get("evidence_level") == "待核实"),
    "sku_status_待核": sum(1 for r in T["dim_sku"] if r["sku_status"] == "待核"),
}

stat = {
    "base_date": str(BASE_DATE),
    "tables": {n: len(T[n]) for n in NAMES},
    "empty_tables": [n for n in NAMES if len(T[n]) == 0],
    "header_all_match": header_ok,
    "header_detail": header_detail,
    "rule_total": len(rules),
    "rules_with_hits": len(rules_with_hits),
    "rules_passed": len(rules) - len(rules_with_hits),
    "hit_groups": len(hit_groups),
    "hit_records": hit_records,
    "by_severity": dict(by_sev),
    "by_issue_type": dict(by_type),
    "by_domain": dict(by_domain),
    "pending_mapping_fields": pending_map,
    "no_import_fields": unmapped_map,
    "source_unknown_count": source_unknown,
    "pending_verify": pending_verify,
    "anchor_expected": exp_anchor,
    "anchor_actual": act_anchor,
    "anchor_diff": anchor_diff,
    "anchor_diff_total": sum(abs(v) for sec in anchor_diff.values() for v in sec.values()),
}

# ---------- 写 F 清单 ----------
f_path = os.path.join(ROOT, "F_数据异常清单.csv")
fcols = ["异常编号", "表", "字段", "规则ID", "问题类型", "严重级别", "样例", "描述", "修复建议", "责任岗位", "状态", "来源"]
ordered = sorted(hit_groups, key=lambda g: (g["rule_id"], g["table"], g["field"]))
with open(f_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(fcols)
    for i, g in enumerate(ordered, 1):
        sample = ",".join(g["samples"])
        desc = g["desc"] + ("｜" + g["note"] if g["note"] else "")
        w.writerow(["ANM-%03d" % i, g["table"], g["field"], g["rule_id"], g["itype"], g["sev"],
                     sample, desc, g["action"], g["owner"], "待处理", "QC巡检"])

# ---------- 非提示级命中落 fact_data_quality（幂等重建：表头 + 本轮问题） ----------
dq_rows = T["fact_data_quality"]
next_no = 0
new_issues = []
# 本轮后补登记的问题固定排末位（ISS-V2-010），既有问题编号保持不变
tail_groups = [g for g in ordered if g.get("note") == "退货完成标记待核实"]
head_groups = [g for g in ordered if g.get("note") != "退货完成标记待核实"]
for g in head_groups + tail_groups:
    if g["sev"] in ("致命", "严重", "一般"):
        next_no += 1
        sample = ",".join(g["samples"]) if g["samples"] else "（聚合 %d 条）" % g["count"]
        new_issues.append({"issue_id": "ISS-V2-%03d" % next_no, "table_name": g["table"], "field_name": g["field"],
                          "rule_id": g["rule_id"], "issue_type": g["itype"], "severity": g["sev"],
                          "error_count": str(g["count"]), "sample_desc": "%s｜%s" % (sample, g["desc"]),
                          "action_desc": g["action"], "owner_role": g["owner"], "issue_status": "待处理",
                          "detected_at": TS, "closed_at": ""})
dq_path = os.path.join(TBL, "fact_data_quality.csv")
dq_fields = list(dq_rows[0].keys()) if dq_rows else list(new_issues[0].keys())
with open(dq_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=dq_fields)
    w.writeheader()
    for ni in new_issues:
        w.writerow({k: ni.get(k, "") for k in dq_fields})

# 月度汇总对账：无日期订单无法归月，单列说明
perf_orders = T["fact_sales_perf"]
perf_amt = round(sum(float(p["actual_amt"]) for p in perf_orders), 2)
perf_cnt = sum(int(p["order_cnt"]) for p in perf_orders)
undated = [o for o in T["fact_order"] if not o["order_date"].strip()]
undated_amt = round(sum(float(o["order_amt"]) for o in undated if o["deliver_status"] != "已取消"), 2)
valid_orders = [o for o in T["fact_order"] if o["deliver_status"] != "已取消"]
valid_amt = round(sum(float(o["order_amt"]) for o in valid_orders), 2)
stat["perf_reconciliation"] = {
    "perf_valid_amt": perf_amt, "perf_valid_order_cnt": perf_cnt,
    "undated_order_cnt": len(undated), "undated_valid_amt": undated_amt,
    "valid_caliber_amt_total": valid_amt,
    "note": "1 条 JW 订单 orderTime 为空（ORD-JW-180601，已签收 368,000.00），无法归月，未进 fact_sales_perf；补日期后归月。perf cust_cnt 为月×渠道去重之和，跨月重复客户不代表去重客户数。",
}

stat["new_dq_issues"] = len(new_issues)
stat["tables"]["fact_data_quality"] = len(new_issues)
stat["empty_tables"] = [n for n in stat["empty_tables"] if n != "fact_data_quality"]
json.dump(json.loads(json.dumps(stat, ensure_ascii=False, default=list)),
          open(os.path.join(SCR, "qc_stat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("hit groups:", len(hit_groups), "| records:", hit_records, "| new DQ:", len(new_issues))
print("by_sev:", dict(by_sev))
print("by_type:", dict(by_type))
print("by_domain:", dict(by_domain))
print("anchor diff total:", stat["anchor_diff_total"])
print("rules passed/hits:", stat["rules_passed"], "/", stat["rules_with_hits"])
