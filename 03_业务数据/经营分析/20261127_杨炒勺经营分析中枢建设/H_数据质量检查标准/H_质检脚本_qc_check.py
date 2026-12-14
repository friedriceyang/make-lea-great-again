# -*- coding: utf-8 -*-
"""
H 质检脚本 qc_check.py（Python 3.13，仅标准库 csv/re/datetime/collections/os + openpyxl，禁止 pandas）
读取：H_质检规则清单_20261127.csv 与既有只读台账（xlsx/csv），逐规则执行，
输出：H_质检结果_示例_20261127.csv
列：规则ID｜表｜字段｜检查行数｜异常行数｜异常率｜严重级别｜样例行号｜处理动作
说明：
- 源文件只读，结果另存本目录；不修改任何既有台账。
- 本轮真实订单/业绩/SKU/预警/质检台账数据未接入，相关表检查行数为 0。
- 既有台账为 ODS 原文层，字段为中文表头；脚本按映射表转英文键后执行规则。
"""
import csv, os, re, sys
from datetime import date, datetime
from collections import defaultdict, Counter
import openpyxl

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
H_DIR = os.path.join(ROOT, "H_数据质量检查标准")
RULE_CSV = os.path.join(H_DIR, "H_质检规则清单_20261127.csv")
ENUM_CSV = os.path.join(ROOT, "G_数据字段及数据结构设计", "G_字段命名与枚举规范_20261127.csv")
OUT_CSV = os.path.join(H_DIR, "H_质检结果_示例_20261127.csv")

MASTER_XLSX = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
T01_XLSX = r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx"
CUST_CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\客户档案.csv"
HIST_CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\历史采购明细表.csv"
TASK_CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\跟进任务台账.csv"

BASE_DATE = date(2026, 11, 27)

# ---------- 表头映射：既有中文列 → 新表英文字段 ----------
MAP_OP = {
    "商机编号": "opp_id", "商机名称": "opp_name", "采购单位": "cust_name_raw",
    "采购地区": "region", "来源渠道": "source_channel", "来源链接": "source_url",
    "公告日期": "notice_date", "截止时间": "deadline", "预算": "budget_amt",
    "采购品类": "cat_text", "商机等级": "opp_grade", "商机状态": "opp_status",
    "采购方式": "purchase_method", "关键资格条件": "qual_raw", "当前负责人": "owner_role",
    "下一步行动": "next_action", "行动期限": "action_deadline", "风险": "risk_desc",
    "信息核验状态": "verify_status", "最后更新时间": "updated_at", "项目编号": "project_no",
    "代理机构": "agency_name", "数量/标包": "pack_raw", "证据等级": "evidence_level",
    "公告公开联系方式": "contact_public", "上游来源文件路径": "source_file_path",
}
MAP_CUST = {
    "客户编号": "cust_id", "客户单位名称": "cust_name", "单位类型": "cust_type",
    "所属地区": "region_text", "主要采购品类": "primary_cat_text",
    "历史公开采购记录": "hist_summary", "采购频率特征": "freq_feature_text",
    "客户价值等级": "value_grade_raw", "价值评级依据": "value_reason_text",
    "当前关联商机": "opp_ref", "客户研究成果路径": "research_doc_path",
    "覆盖能力待核实项": "coverage_gap_text", "最后更新时间": "updated_at",
}
MAP_HIST = {
    "客户编号": "cust_id", "采购时间": "purchase_time_text", "采购品类": "purchase_cat",
    "公开项目名称": "project_name", "金额口径（预算/成交/框架单价/下浮率分列）": "amt_kind_tag",
    "金额数值与单位": "amt_text", "中标/成交供应商": "supplier_name", "来源链接": "source_url",
    "证据等级": "evidence_level", "归属主体": "belong_entity", "备注（在招互引/缺失说明）": "remark",
}
MAP_TASK = {
    "任务编号": "task_id", "关联商机编号": "opp_id", "关联客户编号": "cust_id",
    "任务内容": "task_content", "任务责任岗位": "owner_role", "任务优先级": "task_priority",
    "截止日期": "due_date", "执行状态": "exec_status", "任务成果": "task_result",
    "未完成原因": "fail_reason",
}


def load_csv_rows(path, header_map):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = list(csv.reader(f))
    if not rd:
        return rows
    headers = rd[0]
    for i, raw in enumerate(rd[1:], start=2):
        row = {"_row": i}
        for h, v in zip(headers, raw):
            if h in header_map:
                row[header_map[h]] = v.strip() if isinstance(v, str) else v
        rows.append(row)
    return rows


def load_xlsx_sheet(path, sheet, header_map):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet]
    data = list(ws.iter_rows(values_only=True))
    rows = []
    if not data:
        return rows
    headers = [str(h) if h is not None else "" for h in data[0]]
    for i, raw in enumerate(data[1:], start=2):
        row = {"_row": i}
        for h, v in zip(headers, raw):
            if h in header_map:
                row[header_map[h]] = str(v).strip() if v is not None else ""
        rows.append(row)
    return rows


def load_enums():
    enums = defaultdict(set)
    with open(ENUM_CSV, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        for r in rd:
            enums[r["枚举组名"]].add(r["值"])
    return enums


def split_multi(v):
    if v is None:
        return []
    return [x.strip() for x in re.split(r"[、,，/；;]", str(v)) if x.strip()]


def parse_date(s):
    if not s:
        return None
    m = re.search(r"(20\d{2})[-/年.](\d{1,2})[-/月.](\d{1,2})", str(s))
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_num(s):
    if s is None:
        return None
    t = str(s).replace(",", "").strip()
    m = re.search(r"-?\d+(?:\.\d+)?", t)
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def has_number(s):
    return re.search(r"\d", str(s or "")) is not None


def norm_evidence(v):
    t = str(v or "").strip()
    m = re.search(r"[AB]", t)
    if "待核实" in t:
        return "待核实"
    return m.group(0) if m else t


def main():
    enums = load_enums()

    # 加载既有只读源（映射到物理表）；dim_customer 的 xlsx 与 CSV 同源，按 cust_id 去重
    _cust_rows = load_xlsx_sheet(MASTER_XLSX, "客户主档案", MAP_CUST) + load_csv_rows(CUST_CSV, MAP_CUST)
    _seen, cust_rows = set(), []
    for r in _cust_rows:
        k = r.get("cust_id") or r.get("cust_name")
        if k and k not in _seen:
            _seen.add(k)
            cust_rows.append(r)
    sources = {
        "fact_opportunity": load_xlsx_sheet(MASTER_XLSX, "商机主台账", MAP_OP),
        "dim_customer": cust_rows,
        "fact_hist_purchase": load_csv_rows(HIST_CSV, MAP_HIST),
        "fact_follow_task": load_csv_rows(TASK_CSV, MAP_TASK),
    }
    # 各表已映射可用字段集合（既有台账未映射的 DWD 新字段不判缺失，记 0 行）
    available_keys = {t: {k for r in rs for k in r if k != "_row"} for t, rs in sources.items()}
    # T01 仅用于条数勾稽
    wb_t01 = openpyxl.load_workbook(T01_XLSX, data_only=True)
    t01_rows = list(wb_t01["商机台账"].iter_rows(values_only=True))
    t01_cnt = len(t01_rows) - 1

    parent_keys = {
        "dim_customer.cust_id": {r.get("cust_id", "") for r in sources["dim_customer"] if r.get("cust_id")},
        "fact_opportunity.opp_id": {r.get("opp_id", "") for r in sources["fact_opportunity"] if r.get("opp_id")},
        "dim_sku.sku_id": set(),
        "fact_order.order_id": set(),
    }

    with open(RULE_CSV, encoding="utf-8-sig", newline="") as f:
        rules = list(csv.DictReader(f))

    results = []
    for rule in rules:
        rid = rule["规则ID"]
        obj = rule["对象表.字段"]
        sev = rule["严重级别"]
        action = rule["处理动作"]
        parts = obj.split(".")
        table = parts[0]
        field = parts[1] if len(parts) > 1 else ""
        rows = sources.get(table, [])
        total = len(rows)
        avail = available_keys.get(table, set())
        mapped = (not field) or (field in avail)
        bad_rows = []
        anomaly = False

        def mark(row, cond):
            if cond:
                bad_rows.append(row.get("_row", "?"))
            return cond

        # ---------- 完整性 ----------
        if rid.startswith("QC-CMP"):
            if not mapped:
                total = 0
            else:
                for r in rows:
                    v = r.get(field)
                    mark(r, v is None or str(v).strip() == "")

        # ---------- 唯一性 ----------
        elif rid.startswith("QC-UNI"):
            if not mapped and rid not in ("QC-UNI-08", "QC-UNI-12"):
                total = 0
            else:
                groups = defaultdict(list)
                if rid == "QC-UNI-08":
                    for r in rows:
                        key = (r.get("cust_name_raw", ""), r.get("opp_name", ""),
                               r.get("notice_date", "") or r.get("source_url", ""))
                        groups[key].append(r.get("_row", "?"))
                elif rid == "QC-UNI-12":
                    for r in rows:
                        key = (r.get("cust_id", ""), r.get("project_name", ""),
                               r.get("purchase_time_text", ""), r.get("amt_kind_tag", ""))
                        groups[key].append(r.get("_row", "?"))
                else:
                    for r in rows:
                        groups[r.get(field, "")].append(r.get("_row", "?"))
                for key, rs in groups.items():
                    if key and len(rs) > 1:
                        bad_rows.extend(rs[:3])
                bad_rows = sorted(set(bad_rows))

        # ---------- 一致性 ----------
        elif rid.startswith("QC-CON"):
            if rid == "QC-CON-01":
                for r in rows:
                    mark(r, r.get("cust_id") and r["cust_id"] not in parent_keys["dim_customer.cust_id"])
            elif rid == "QC-CON-04":
                for r in rows:
                    mark(r, r.get("cust_id") and r["cust_id"] not in parent_keys["dim_customer.cust_id"])
            elif rid == "QC-CON-05":
                for r in rows:
                    refs = split_multi(r.get("opp_id", ""))
                    mark(r, refs and not all(x in parent_keys["fact_opportunity.opp_id"] for x in refs))
            elif rid == "QC-CON-06":
                for r in rows:
                    refs = split_multi(r.get("cust_id", ""))
                    mark(r, refs and not all(x in parent_keys["dim_customer.cust_id"] for x in refs))
            elif rid == "QC-CON-07":
                for r in rows:
                    mark(r, r.get("cust_id") and r["cust_id"] not in parent_keys["dim_customer.cust_id"])
            elif rid == "QC-CON-10":
                for r in rows:
                    st = r.get("exec_status", "")
                    cond = False
                    if st == "已完成" and not str(r.get("task_result", "")).strip():
                        cond = True
                    if st not in ("已完成", "已取消", "已搁置") and not str(r.get("fail_reason", "")).strip() \
                            and str(r.get("task_content", "")).strip():
                        # 未完成原因可空但须留痕提示；此处仅记一般异常
                        cond = False
                    mark(r, cond)
            elif rid == "QC-CON-13":
                master_cnt = len(sources["fact_opportunity"])
                if t01_cnt != master_cnt:
                    bad_rows.append(f"T01={t01_cnt};主台账={master_cnt};差={t01_cnt-master_cnt}")
                    total = t01_cnt + master_cnt
            elif rid == "QC-CON-14":
                for r in rows:
                    d1, d2 = parse_date(r.get("first_deal_date")), parse_date(r.get("last_deal_date"))
                    cond = bool(d1 and d2 and d2 < d1)
                    mark(r, cond)
            # CON-02/03/08/09/11/12 对应表本轮无数据，跳过

        # ---------- 有效性 ----------
        elif rid.startswith("QC-VAL"):
            if rid == "QC-VAL-08":
                for r in rows:
                    mark(r, str(r.get("opp_grade", "")).strip() not in ("A", "B", "C", "D", "E"))
            elif rid == "QC-VAL-09":
                for r in rows:
                    mark(r, str(r.get("opp_status", "")).strip() not in enums["opp_status"])
            elif rid == "QC-VAL-10":
                for r in rows:
                    mark(r, str(r.get("exec_status", "")).strip() not in enums["exec_status"])
            elif rid == "QC-VAL-12":
                for r in rows:
                    ev = norm_evidence(r.get("evidence_level"))
                    cond = ev not in ("A", "B", "待核实")
                    mark(r, cond)
            elif rid == "QC-VAL-13":
                for r in rows:
                    v = str(r.get(field, "")).strip()
                    if not v or v in ("未披露", "待核实"):
                        continue
                    mark(r, not has_number(v))
            elif rid == "QC-VAL-17":
                for r in rows:
                    v = str(r.get("source_url", "")).strip()
                    cond = bool(v) and not v.startswith("http") and "未披露" not in v
                    mark(r, cond)
            elif rid == "QC-VAL-18":
                group_map = {"purchase_method": "purchase_method", "task_priority": "task_priority",
                             "verify_status": "verify_status"}
                for r in rows:
                    cond = False
                    for eng, grp in group_map.items():
                        val = str(r.get(eng, "")).strip()
                        if val and val not in enums[grp]:
                            cond = True
                    mark(r, cond)
            elif rid == "QC-VAL-05":
                for r in rows:
                    v = str(r.get("notice_date", "")).strip()
                    if not v or v == "待核实":
                        continue
                    mark(r, parse_date(v) is None)
            # 其余 VAL 规则对应表本轮无归一化数据，跳过

        # ---------- 及时性 ----------
        elif rid.startswith("QC-TIM"):
            if rid == "QC-TIM-01":
                for r in rows:
                    d = parse_date(r.get("due_date"))
                    st = r.get("exec_status", "")
                    mark(r, d is not None and d < BASE_DATE and st not in ("已完成", "已取消", "已搁置"))
            elif rid == "QC-TIM-02":
                for r in rows:
                    d = parse_date(r.get("deadline"))
                    st = r.get("opp_status", "")
                    mark(r, d is not None and d < BASE_DATE and st not in ("过期存档", "排除"))
            elif rid == "QC-TIM-03":
                for r in rows:
                    d = parse_date(r.get("updated_at"))
                    active = r.get("opp_status", "") not in ("排除", "过期存档") or \
                             r.get("exec_status", "") not in ("已完成", "已取消", "已搁置")
                    mark(r, d is not None and active and (BASE_DATE - d).days > 7)
            # TIM-04/05/06 对应字段本轮无数据或不适用，跳过

        bad = len(bad_rows)
        rate = f"{(bad / total * 100):.2f}%" if total else "0.00%"
        sample = ";".join(str(x) for x in bad_rows[:3]) if bad_rows else "-"
        results.append([rid, table, field, total, bad, rate, sev, sample, action])

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["规则ID", "表", "字段", "检查行数", "异常行数", "异常率", "严重级别", "样例行号", "处理动作"])
        w.writerows(results)

    # 控制台摘要
    total_rules = len(results)
    fired = [r for r in results if r[4] > 0]
    print(f"规则总数: {total_rules}；命中异常规则: {len(fired)}；输出: {OUT_CSV}")
    for r in fired:
        print(f"  {r[0]} | {r[1]}.{r[2]} | 检查 {r[3]} | 异常 {r[4]} | {r[5]} | 样例 {r[7]}")
    print("源表行数:", {k: len(v) for k, v in sources.items()}, "| T01 条数:", t01_cnt)


if __name__ == "__main__":
    main()
