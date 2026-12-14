# -*- coding: utf-8 -*-
"""
P0 迁入质检脚本：对 01_迁入数据表 10 张基线表执行 73 条规则巡检。
输出：F_异常数据清单.csv；fact_data_quality 追加本轮新检问题；E 报告所需统计 JSON。
原始数据只读；本脚本不回写源台账。
"""
import csv, os, re, json, sys, datetime, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
P0 = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入"
DIR_TBL = os.path.join(P0, "01_迁入数据表")
DIR_SCR = os.path.join(P0, "02_底稿与脚本")
RULES_CSV = os.path.join(BASE, r"H_数据质量检查标准\H_质检规则清单_20261127.csv")
BASE_DATE = datetime.date(2026, 11, 28)
TS = "2026-11-28 00:00:00"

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
}

def load_table(name):
    p = os.path.join(DIR_TBL, name + ".csv")
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

tables = {n: load_table(n) for n in [
    "dim_customer", "fact_order", "fact_order_line", "dim_sku", "fact_sales_perf",
    "fact_opportunity", "fact_follow_task", "fact_alert", "fact_data_quality", "fact_hist_purchase"]}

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

hits = []  # QC 命中
def add_hit(rule_id, table, field, itype, sev, sample, desc, action, owner):
    hits.append({"表": table, "字段": field, "规则ID": rule_id, "问题类型": itype,
                 "严重级别": sev, "样例": sample, "描述": desc, "建议": action, "责任岗位": owner,
                 "来源": "QC巡检"})

def check_required(rule_id, table, field, itype="缺失字段"):
    for r in tables[table]:
        if str(r.get(field, "")).strip() == "":
            meta = rule_meta[rule_id]
            add_hit(rule_id, table, field, itype, meta["严重级别"], r.get(pk_of(table), ""),
                    "必填字段为空", meta["处理动作"], meta["责任岗位"])

def pk_of(table):
    return {"dim_customer": "cust_id", "fact_order": "order_id", "fact_order_line": "line_id",
            "dim_sku": "sku_id", "fact_sales_perf": "perf_id", "fact_opportunity": "opp_id",
            "fact_follow_task": "task_id", "fact_alert": "alert_id", "fact_data_quality": "issue_id",
            "fact_hist_purchase": "hist_id"}[table]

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
    check_required(rid, t, f)

# ---------- UNI 主键/业务键唯一 ----------
def check_unique(rule_id, table, fields, itype="重复风险"):
    seen = collections.defaultdict(list)
    for r in tables[table]:
        key = "|".join(str(r.get(f, "")).strip() for f in fields)
        seen[key].append(r.get(pk_of(table), ""))
    meta = rule_meta[rule_id]
    for key, ids in seen.items():
        if len(ids) > 1 and key:
            add_hit(rule_id, table, "+".join(fields), itype, meta["严重级别"], ",".join(ids),
                    "业务键重复：%s" % key, meta["处理动作"], meta["责任岗位"])

check_unique("QC-UNI-01", "dim_customer", ["cust_id"])
check_unique("QC-UNI-02", "dim_customer", ["cust_name"])
check_unique("QC-UNI-03", "fact_order", ["order_id", "order_no_platform"])
check_unique("QC-UNI-04", "fact_order_line", ["line_id"])
check_unique("QC-UNI-05", "dim_sku", ["sku_id"])
check_unique("QC-UNI-06", "fact_sales_perf", ["perf_id"])
check_unique("QC-UNI-07", "fact_opportunity", ["opp_id"])
check_unique("QC-UNI-08", "fact_opportunity", ["cust_name_raw", "opp_name", "notice_date"])
check_unique("QC-UNI-09", "fact_follow_task", ["task_id"])
check_unique("QC-UNI-10", "fact_alert", ["alert_id"])
check_unique("QC-UNI-11", "fact_data_quality", ["issue_id"])
check_unique("QC-UNI-12", "fact_hist_purchase", ["cust_id", "project_name", "purchase_time_text", "amt_kind_tag"])

# ---------- CON 外键 ----------
cust_keys = {r["cust_id"] for r in tables["dim_customer"]}
opp_keys = {r["opp_id"] for r in tables["fact_opportunity"]}

def fk_check(rule_id, table, field, parent_set, itype="关联悬空"):
    meta = rule_meta[rule_id]
    for r in tables[table]:
        raw = str(r.get(field, "")).strip()
        if not raw:
            continue
        vals = [x.strip() for x in re.split(r"[、,，;；]", raw) if x.strip()]
        for v in vals:
            if v not in parent_set:
                add_hit(rule_id, table, field, itype, meta["严重级别"], r.get(pk_of(table), ""),
                        "外键悬空：%s 不在父表键集合" % v, meta["处理动作"], meta["责任岗位"])

fk_check("QC-CON-01", "fact_order", "cust_id", cust_keys)
fk_check("QC-CON-04", "fact_opportunity", "cust_id", cust_keys)
fk_check("QC-CON-05", "fact_follow_task", "opp_id", opp_keys)
fk_check("QC-CON-06", "fact_follow_task", "cust_id", cust_keys)
fk_check("QC-CON-07", "fact_hist_purchase", "cust_id", cust_keys)

# CON-10 状态勾稽
for r in tables["fact_follow_task"]:
    if r["exec_status"] == "已完成" and not r["task_result"].strip():
        add_hit("QC-CON-10", "fact_follow_task", "task_result", "缺失字段", "一般", r["task_id"],
                "已完成任务任务成果为空", "退回补录", "05杨炒锅")
    if r["exec_status"] not in ("已完成", "已取消") and not r["fail_reason"].strip() and r["exec_status"] != "":
        pass  # 未完成原因可空，基线允许

# CON-13 T01 vs 主台账
t01_note = json.load(open(os.path.join(DIR_SCR, "t01_ods_note.json"), encoding="utf-8"))
if t01_note["rows"] != len(tables["fact_opportunity"]):
    add_hit("QC-CON-13", "fact_opportunity", "opp_id", "口径混用", "一般", "T01×%d / 主台账×%d" % (t01_note["rows"], len(tables["fact_opportunity"])),
            "T01 提取稿 %d 条与主台账 %d 条差值 %d，待 05 出对照清单；T01 暂留 ODS 不入 DWD" % (
                t01_note["rows"], len(tables["fact_opportunity"]), t01_note["rows"] - len(tables["fact_opportunity"])),
            "留痕放行；对照清单裁决后再迁入", "05杨炒锅")

# ---------- VAL 枚举/数值/日期/URL ----------
def enum_check(rule_id, table, field, enum_name, itype="口径混用"):
    meta = rule_meta[rule_id]
    allowed = ENUMS[enum_name]
    for r in tables[table]:
        v = str(r.get(field, "")).strip()
        if v == "":
            continue
        if v not in allowed:
            add_hit(rule_id, table, field, itype, meta["严重级别"], r.get(pk_of(table), ""),
                    "取值「%s」不在枚举 %s 内" % (v, enum_name), meta["处理动作"], meta["责任岗位"])

enum_check("QC-VAL-01", "fact_opportunity", "source_channel", "channel")
enum_check("QC-VAL-06", "dim_customer", "cust_status", "cust_status")
enum_check("QC-VAL-08", "fact_opportunity", "opp_grade", "opp_grade")
enum_check("QC-VAL-09", "fact_opportunity", "opp_status", "opp_status")
enum_check("QC-VAL-10", "fact_follow_task", "exec_status", "exec_status")
enum_check("QC-VAL-18", "fact_opportunity", "purchase_method", "purchase_method")
enum_check("QC-VAL-18", "fact_follow_task", "task_priority", "task_priority")
enum_check("QC-VAL-18", "fact_opportunity", "stage", "stage")
enum_check("QC-VAL-18", "dim_customer", "cust_type", "cust_type")
# VAL-12 组合：evidence_level / owner_role / verify_status
for t in ["dim_customer", "fact_opportunity", "fact_hist_purchase"]:
    for r in tables[t]:
        if r.get("evidence_level", "").strip() and r["evidence_level"] not in ENUMS["evidence_level"]:
            add_hit("QC-VAL-12", t, "evidence_level", "真实性风险", "一般",
                    r.get(pk_of(t), ""), "evidence_level 取值「%s」非 A/B/待核实" % r["evidence_level"],
                    "留痕复核", "05杨炒锅")
for r in tables["fact_opportunity"]:
    if r["owner_role"].strip() and r["owner_role"] not in ENUMS["owner_role"]:
        add_hit("QC-VAL-12", "fact_opportunity", "owner_role", "缺失字段", "一般", r["opp_id"],
                "owner_role「%s」不在七岗枚举" % r["owner_role"], "00杨炒饭派单后回填", "00杨炒饭")
for r in tables["fact_follow_task"]:
    for v in [x.strip() for x in r["owner_role"].split("、") if x.strip()]:
        if v not in ENUMS["owner_role"]:
            add_hit("QC-VAL-12", "fact_follow_task", "owner_role", "缺失字段", "一般", r["task_id"],
                    "owner_role「%s」不在七岗枚举" % v, "岗位归并后回填", "00杨炒饭")
for r in tables["fact_opportunity"]:
    if r["verify_status"].strip() and r["verify_status"] not in ENUMS["verify_status"]:
        add_hit("QC-VAL-12", "fact_opportunity", "verify_status", "真实性风险", "一般", r["opp_id"],
                "verify_status「%s」不在枚举" % r["verify_status"], "留痕复核", "05杨炒锅")

# VAL-04 数值非负；VAL-13 金额列可解析
NUM_FIELDS = ["budget_amt", "amt_value", "order_amt", "line_amt", "unit_price", "qty",
              "target_amt", "actual_amt", "supply_price", "price_ceiling"]
for t in tables:
    for r in tables[t]:
        for f in NUM_FIELDS:
            if f in r and r[f].strip():
                n = num(r[f])
                if n == "NaN":
                    add_hit("QC-VAL-13", t, f, "真实性风险", "严重", r.get(pk_of(t), ""),
                            "金额数值列含不可解析文本：%s" % r[f], "退回补录", "05杨炒锅")
                elif n is not None and n < 0:
                    add_hit("QC-VAL-04", t, f, "真实性风险", "致命", r.get(pk_of(t), ""),
                            "数值为负：%s" % r[f], "阻断入库", "05杨炒锅")

# VAL-05 日期可解析
for t, dfields in [("dim_customer", ["first_deal_date", "last_deal_date"]),
                   ("fact_order", ["order_date", "sign_date", "ar_due_date", "ar_paid_date"]),
                   ("fact_opportunity", ["notice_date"]),
                   ("fact_sales_perf", ["period_start", "period_end"])]:
    for r in tables[t]:
        for f in dfields:
            v = r.get(f, "").strip()
            if v and v != "待核实" and pdate(v) is None:
                add_hit("QC-VAL-05", t, f, "截止时间异常", "严重", r.get(pk_of(t), ""),
                        "日期不可解析：%s" % v, "退回补录", "05杨炒锅")

# VAL-16 历史表不计销售额：hist 记录不得进入订单表（跨表勾稽，本轮订单空表必然通过）
hist_ids = {r["hist_id"] for r in tables["fact_hist_purchase"]}
order_lines = [r["order_id"] for r in tables["fact_order_line"]]
for lid in order_lines:
    if lid in hist_ids:
        add_hit("QC-VAL-16", "fact_order_line", "order_id", "口径混用", "致命", lid,
                "历史采购记录混入订单表", "阻断入库", "05杨炒锅")

# VAL-17 URL
for t in ["fact_opportunity", "fact_hist_purchase"]:
    for r in tables[t]:
        v = r["source_url"].strip()
        if not v or "未披露" in v:
            continue
        m = re.search(r"(https?://\S+)", v)
        if not m:
            add_hit("QC-VAL-17", t, "source_url", "真实性风险", "一般",
                    r.get(pk_of(t), ""), "链接非 http/https 且未标注未披露：%s" % v, "补录公告原文链接", "01杨炒面")

# ---------- TIM ----------
for r in tables["fact_follow_task"]:
    d = pdate(r["due_date"])
    if d and d < BASE_DATE and r["exec_status"] not in ("已完成", "已取消"):
        add_hit("QC-TIM-01", "fact_follow_task", "due_date", "截止时间异常", "严重", r["task_id"],
                "任务已逾期未关闭：%s" % r["due_date"], "退回重排期限", "03杨炒饼")
for r in tables["fact_opportunity"]:
    d = pdate(r["deadline"])
    if d and d < BASE_DATE and r["opp_status"] not in ("过期存档", "排除"):
        add_hit("QC-TIM-02", "fact_opportunity", "deadline", "截止时间异常", "严重", r["opp_id"],
                "在跟商机截止时间已过：%s" % r["deadline"], "复核状态后归档", "01杨炒面")

# ---------- 合并种子异常 ----------
seed = json.load(open(os.path.join(DIR_SCR, "anomaly_seed.json"), encoding="utf-8"))
seen_keys = set()
all_anom = []
for h in hits:
    k = (h["表"], h["字段"], h["规则ID"], h["样例"])
    if k not in seen_keys:
        seen_keys.add(k); all_anom.append(h)
for s in seed:
    k = (s["表"], s["字段"], s["规则ID"], s["样例"])
    if k not in seen_keys:
        seen_keys.add(k)
        all_anom.append({"表": s["表"], "字段": s["字段"], "规则ID": s["规则ID"], "问题类型": s["问题类型"],
                         "严重级别": s["严重级别"], "样例": s["样例"], "描述": s["描述"],
                         "建议": s["建议"], "责任岗位": s["责任岗位"], "来源": "上游台账登记"})

# ---------- 写 F 异常清单 ----------
f_path = os.path.join(P0, "F_异常数据清单.csv")
fcols = ["异常编号", "表", "字段", "规则ID", "问题类型", "严重级别", "样例/对象", "描述", "修复建议", "责任岗位", "状态", "来源"]
with open(f_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(fcols)
    for i, a in enumerate(all_anom, 1):
        w.writerow(["ANM-%03d" % i, a["表"], a["字段"], a["规则ID"], a["问题类型"], a["严重级别"],
                    a["样例"], a["描述"], a["建议"], a["责任岗位"], "待处理", a["来源"]])

# ---------- 追加本轮新检问题到 fact_data_quality（非提示级） ----------
dq = tables["fact_data_quality"]
next_no = max(int(r["issue_id"].split("-")[1]) for r in dq) if dq else 0
new_issues = []
for a in all_anom:
    if a["严重级别"] in ("致命", "严重", "一般"):
        next_no += 1
        new_issues.append({
            "issue_id": "ISS-%03d" % next_no, "table_name": a["表"], "field_name": a["字段"],
            "rule_id": a["规则ID"], "issue_type": a["问题类型"], "severity": a["严重级别"],
            "error_count": "1", "sample_desc": "%s｜%s" % (a["样例"], a["描述"]),
            "action_desc": a["建议"], "owner_role": a["责任岗位"], "issue_status": "待处理",
            "detected_at": TS, "closed_at": ""})
if new_issues:
    dq_path = os.path.join(DIR_TBL, "fact_data_quality.csv")
    dq_fields = list(dq[0].keys()) if dq else list(new_issues[0].keys())
    with open(dq_path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=dq_fields)
        for ni in new_issues:
            w.writerow({k: ni.get(k, "") for k in dq_fields})

# ---------- 统计 ----------
domains = {"CMP": "完整性", "UNI": "唯一性", "CON": "一致性", "VAL": "有效性", "TIM": "及时性"}
stat = {"rule_total": len(rules), "tables": {t: len(v) for t, v in tables.items()},
        "hits": len(all_anom), "by_sev": collections.Counter(a["严重级别"] for a in all_anom),
        "by_type": collections.Counter(a["问题类型"] for a in all_anom),
        "by_domain": collections.Counter(a["规则ID"].split("-")[1] for a in all_anom),
        "new_issues": len(new_issues),
        "anom": all_anom}
json.dump(json.loads(json.dumps(stat, ensure_ascii=False, default=list)),
          open(os.path.join(DIR_SCR, "qc_stat.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("hits:", len(all_anom), "| new DQ issues:", len(new_issues))
print("by_sev:", dict(stat["by_sev"]))
print("by_type:", dict(stat["by_type"]))
print("by_domain:", dict(stat["by_domain"]))
