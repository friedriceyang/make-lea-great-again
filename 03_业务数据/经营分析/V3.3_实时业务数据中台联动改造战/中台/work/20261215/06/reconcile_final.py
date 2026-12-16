# -*- coding: utf-8 -*-
"""
06杨炒勺 · 2026-12-15 只读经营复算
- 以 SQLite read-only URI 打开 ops.db，全程不写库、不改看板文件。
- 输出 metrics_20261215.json：含 SQL、查询时间、结果、无法复算项。
"""
import sqlite3, pathlib, json, datetime, re

BASE = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台")
DB = BASE / "data" / "ops.db"
OUT = BASE / "work" / "20261215" / "06" / "metrics_20261215.json"
BASE_DATE = datetime.date(2026, 12, 15)
RUN_AT = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
DB_MTIME = datetime.datetime.fromtimestamp(DB.stat().st_mtime).isoformat(timespec="seconds")

uri = DB.as_uri() + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

def rows(sql, args=()):
    return [dict(r) for r in cur.execute(sql, args).fetchall()]

def one(sql, args=()):
    r = cur.execute(sql, args).fetchone()
    return dict(r) if r else None

metrics = {"meta": {
    "role": "06杨炒勺·销售复盘队员",
    "task": "2026-12-15 交互调度只读经营复算",
    "db_path": str(DB),
    "db_uri_readonly": uri,
    "db_mtime": DB_MTIME,
    "query_run_at": RUN_AT,
    "base_date": BASE_DATE.isoformat(),
    "readonly": True,
    "write_db": False,
    "caliber_notes": [
        "中台 v37_orders 为 G采通下单口径（JW军网+JD京东），金额字段 amount，含进行中·非终值。",
        "backend_monthly 为后台批次台账口径；两套口径不相加、不相减、不混算。",
        "orders 表为 V3.1 交易明细台账口径（业务日期/全渠道/正向红冲分列），与 v37_orders 不同源。",
        "BI 为独立看板口径，本轮未取数，不引用旧截图充当今日值。",
        "数字分层：内部历史数据 / 公开来源事实 / 待验证假设；未授权不外联、不报价、不承诺供货。",
    ],
}}

# ---------- 1. v37_orders ----------
m = {}
m["max_order_date"] = one("SELECT MAX(order_date) mx, MIN(order_date) mn FROM v37_orders")
m["sql_max"] = "SELECT MAX(order_date) mx, MIN(order_date) mn FROM v37_orders"

# 12-01~12-11 区间（period=2026-12）
win = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt
             FROM v37_orders WHERE period='2026-12' AND order_date>='2026-12-01' AND order_date<='2026-12-11'""")
m["window_1201_1211"] = win
m["sql_window"] = "SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND order_date>='2026-12-01' AND order_date<='2026-12-11'"
m["amount_field"] = "amount (REAL, 元)"
m["includes_inprogress"] = True

m["status_breakdown"] = rows("""SELECT status, status_code, COUNT(*) cnt, ROUND(SUM(amount),2) amt
    FROM v37_orders WHERE period='2026-12' GROUP BY status,status_code ORDER BY cnt DESC""")
m["sql_status_breakdown"] = "SELECT status,status_code,COUNT(*) cnt,ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' GROUP BY status,status_code ORDER BY cnt DESC"

fin = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders
             WHERE period='2026-12' AND status LIKE '完成%'""")
intr = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders
              WHERE period='2026-12' AND status='进行中'""")
canc = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders
              WHERE period='2026-12' AND status='已取消'""")
m["finished"] = fin; m["intransit_inprogress"] = intr; m["canceled"] = canc

# 92单/67.12万 复现核对
match92 = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders
                 WHERE period='2026-12' AND status='进行中'""")
m["match_92_6712"] = {
    "morning_scan_claim": "92单 / 67.12万元 在途",
    "reproduced_by_status_field": match92,
    "sql": "SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-12' AND status='进行中'",
    "verdict": "可复现：status='进行中' 92 单 / 671,156.55 元（67.12 万）；与 backend_monthly id=9 intransit_cnt/intransit_amt 一致。",
}

# 12-11 当日
m["orders_on_1211"] = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt,
    SUM(CASE WHEN status='进行中' THEN 1 ELSE 0 END) inprogress_cnt,
    ROUND(SUM(CASE WHEN status='进行中' THEN amount ELSE 0 END),2) inprogress_amt
    FROM v37_orders WHERE order_date='2026-12-11'""")
# 12-12~12-15 缺口
m["gap_1212_1215"] = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders
                            WHERE order_date>='2026-12-12'""")
m["gap_note"] = "12-12~12-15 订单 0 单；max(order_date)=2026-12-11，缺口属实（后台登录/授权未具备，未取数）。"

# 按来源
m["by_source"] = rows("""SELECT source, COUNT(*) cnt, ROUND(SUM(amount),2) amt
                         FROM v37_orders WHERE period='2026-12' GROUP BY source""")

# 11月参考（后台月表，非 v37 明细叠加口径）
m["nov_backend_monthly"] = rows("""SELECT id,source,order_cnt,amt,finished_cnt,finished_amt,
    intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,basis,updated_at
    FROM backend_monthly WHERE period='2026-11' ORDER BY id""")
m["nov_v37_detail"] = one("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM v37_orders WHERE period='2026-11'""")
m["nov_v37_detail_note"] = "v37_orders 11月明细含多批次快照叠加，805单/534.74万不可直接当业绩基数；11月业绩基数以 backend_monthly 与口径汇报为准。"
metrics["orders"] = m

# ---------- 2. v37_inquiry ----------
i = {}
i["total"] = one("SELECT COUNT(*) cnt FROM v37_inquiry")["cnt"]
i["web_cnt"] = one("SELECT COUNT(*) cnt FROM v37_inquiry WHERE inq_id LIKE 'WEB-%'")["cnt"]
i["crcc_cnt"] = one("SELECT COUNT(*) cnt FROM v37_inquiry WHERE src='crcc'")["cnt"]
i["web_src_match"] = one("SELECT COUNT(*) cnt FROM v37_inquiry WHERE src='web核验'")["cnt"]
i["all_status"] = rows("SELECT status, COUNT(*) cnt FROM v37_inquiry GROUP BY status")

rows_all = rows("SELECT inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,status,remark FROM v37_inquiry")
expired_active=0; future=0; unparsed=0
buckets={"0-3天":0,"4-7天":0,"8-15天":0,"16-30天":0,">30天":0}
unparsed_rows=[]
for r in rows_all:
    dl=(r["deadline"] or "").strip()
    mt=re.match(r"^(\d{4}-\d{2}-\d{2})", dl)
    if not mt:
        unparsed+=1; unparsed_rows.append(r["inq_id"]); continue
    d=datetime.date.fromisoformat(mt.group(1))
    if d < BASE_DATE:
        expired_active+=1
        age=(BASE_DATE-d).days
        if age<=3: buckets["0-3天"]+=1
        elif age<=7: buckets["4-7天"]+=1
        elif age<=15: buckets["8-15天"]+=1
        elif age<=30: buckets["16-30天"]+=1
        else: buckets[">30天"]+=1
    else:
        future+=1
i["expired_active_cnt"]=expired_active
i["future_cnt"]=future
i["unparsed_cnt"]=unparsed
i["unparsed_inq_ids"]=unparsed_rows
i["aging_buckets_expired"]=buckets
i["sql_expired"] = "deadline 以 'YYYY-MM-DD' 前缀解析；deadline < 2026-12-15 且 status='进行中'；days_left 为导入快照，不作活跃判断依据。"

def get_inq(inq):
    return rows("""SELECT inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,status
                   FROM v37_inquiry WHERE inq_id=?""", (inq,))
i["three_inqs"] = [
    {"inq_id":"V37-I70193","morning_scan":"成渝中线 18.37万 过期7天", "row":get_inq("V37-I70193")},
    {"inq_id":"V37-I70484","morning_scan":"沈铁四电 4.37万 过期5天", "row":get_inq("V37-I70484")},
    {"inq_id":"V37-I70441","morning_scan":"深江铁路 0.93万 过期3天", "row":get_inq("V37-I70441")},
]
# 过期天数复算
for t in i["three_inqs"]:
    row=t["row"][0]
    mt=re.match(r"^(\d{4}-\d{2}-\d{2})", row["deadline"])
    d=datetime.date.fromisoformat(mt.group(1))
    t["age_days_as_of_1215"]=(BASE_DATE-d).days

i["cqit_duplicate"] = rows("""SELECT inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,remark,status
    FROM v37_inquiry WHERE inq_id IN ('WEB-20261210-002','WEB-20261214-002')""")
i["cqit_duplicate_note"] = "两行 buyer/name/province/pub/budget/remark 完全一致，deadline 为文本'待核（获取采购文件 2026-12-15）'，days_left 为空；判定重复待 05 按 URL+单位+项目名合并。"
metrics["inquiry"]=i

# ---------- 3. approvals ----------
a={}
a["total"]=one("SELECT COUNT(*) cnt FROM approvals")["cnt"]
a["pending_cnt"]=one("SELECT COUNT(*) cnt FROM approvals WHERE status NOT IN ('已批准','已驳回','已完结')")["cnt"]
a["status_groups"]=rows("SELECT status, COUNT(*) cnt, GROUP_CONCAT(apr_id) ids FROM approvals GROUP BY status")
a["sql_pending"]="SELECT COUNT(*) cnt FROM approvals WHERE status NOT IN ('已批准','已驳回','已完结')"
a["columns"]=[c["name"] for c in cur.execute("PRAGMA table_info(approvals)").fetchall()]
a["rows"]=rows("SELECT apr_id,obj,action,status,approver,period,receipt,source FROM approvals")
# 最早等待：无结构化提交时间，仅 APR 三条 receipt 文本含 2026-11-29 13:30
apr3=[r for r in a["rows"] if r["apr_id"].startswith("APR-V2")]
a["oldest_submit_text"]="2026-11-29 13:30（APR-V2-001/002/003 receipt 文本，内部台账登记提交）"
submit=datetime.date(2026,11,29)
a["oldest_wait_days_inferred"]=(BASE_DATE-submit).days
a["schema_blocker"]="approvals 表无 created_at/decided_at/scope/expires_at 结构化字段；等待天数为 receipt 文本推断，非时间戳计算；批复范围与有效期缺证据字段。"
metrics["approvals"]=a

# ---------- 4. 红冲 / 同号 ----------
rf={}
rf["source_table"]="orders（V3.1 交易明细台账口径，amt<0 即红冲/退款负向行）"
rf["redflush"]=one("""SELECT COUNT(*) rows_cnt, COUNT(DISTINCT cust_id) cust_cnt, ROUND(SUM(amt),2) total_amt
                      FROM orders WHERE amt<0""")
rf["by_cust"]=rows("""SELECT cust_id, COUNT(*) rows_cnt, ROUND(SUM(amt),2) amt FROM orders
                      WHERE amt<0 GROUP BY cust_id ORDER BY amt""")
rf["cust_names"]={r["cust_id"]:r["name"] for r in rows("SELECT cust_id,name FROM customers")}
# 同号重复：跨客户同 order_id 3 组；同客户重复多为红冲正负配对
dup=rows("""SELECT order_id, COUNT(*) n, COUNT(DISTINCT cust_id) custs, ROUND(SUM(amt),2) amt
            FROM orders GROUP BY order_id HAVING n>1 ORDER BY custs DESC, n DESC""")
rf["same_id_groups_cross_cust"]=[d for d in dup if d["custs"]>1]
rf["same_id_groups_same_cust_offset"]=[d for d in dup if d["custs"]==1]
rf["same_id_note"]="按重复 order_id 推断：跨客户同号 3 组（custs=2），同客户重复 5 组金额配对为 0（疑红冲正负配对）。orders 表无红冲凭证号/原始单号字段，'同号3组'是否即此口径须后台凭证核实。"
rf["schema_blocker"]="后台红冲凭证权限不足；orders 无凭证号/原单号/审批人字段，红冲归因与外联资格不能仅凭本地表认定。"
metrics["redflush"]=rf

# ---------- 5. 12月进度情景 ----------
d={}
win_amt=win["amt"]; win_cnt=win["cnt"]
days=11  # 12-01~12-11 日历日
d["actual_window"]="2026-12-01~2026-12-11"
d["calendar_days"]=days
d["actual_cnt"]=win_cnt
d["actual_amt"]=win_amt
d["daily_avg_amt"]=round(win_amt/days,2)
d["extrapolated_31d_linear"]=round(win_amt/days*31,2)
d["nov_base_morning_scan_wan"]=306.66
d["nov_base_db"]={
    "backend_id30_all_status_wan": round(3185700.05/10000,2),
    "backend_id30_excl_cancel_wan": round(2971838.15/10000,2),
    "backend_id30_finished_wan": round(2525575.64/10000,2),
    "note":"306.66万 在 ops.db 任一口径表中均未复现，属晨扫引用基数，口径待核；DB 内 11月后台口径为 318.57万全状态 / 297.18万剔取消 / 252.56万完成。",
}
d["ratio_to_30666"]=round(win_amt/(306.66*10000),4)
d["plan_target_missing"]=True
d["achievement_rate"]="不输出：月度计划数缺失；内部任务完成率不等于销售成功率，不自我认定成交。"
d["scenario_caveats"]=[
    "线性外推假设日均不变，未计周末、大单波动、季节性与在途转完成/取消；仅为情景参考，不是销售预测或承诺。",
    "12月金额含进行中（在途 92单/67.12万），非终值；完成口径需待收货/复核后再算。",
    "12-12~12-15 未取数，外推不代表当月真实进度。",
]
metrics["december_scenario"]=d

# ---------- 无法复算 / 阻断 ----------
metrics["unreconciled"]=[
    {"item":"11月全月 306.66万","status":"DB 内未复现","detail":"backend_monthly 11月合计行：id=8 308.29万、id=30 318.57万；口径汇报剔除取消 297.18万、完成 252.56万；无 306.66万对应行。"},
    {"item":"12月月度计划/目标值","status":"缺失","detail":"中台无月度计划字段，不输出达成率。"},
    {"item":"红冲凭证与同号3组定性","status":"schema/权限阻断","detail":"orders 无凭证号、原单号、审批人；后台红冲凭证权限不足。"},
    {"item":"12-12~12-15 订单与在途流转","status":"取数缺口","detail":"后台登录/授权未具备，04 未取数；在途 92 单是否转完成/取消未知。"},
    {"item":"三条过期询比接/弃/延期结论","status":"待 01 书面定性","detail":"I70193/I70484/I70441 仍挂进行中，无接弃结论，不能计转化。"},
    {"item":"approvals 批复时间与授权范围","status":"schema 阻断","detail":"无 decided_at/scope/expires_at，等待天数为文本推断。"},
]

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
con.close()

# 控制台核对输出
print("OUT:", OUT)
print("window:", win)
print("finished/intransit/canceled:", fin, intr, canc)
print("92/6712:", match92)
print("inquiry: total", i["total"], "web", i["web_cnt"], "expired_active", i["expired_active_cnt"],
      "future", i["future_cnt"], "unparsed", i["unparsed_cnt"])
print("buckets:", buckets)
print("approvals total/pending:", a["total"], a["pending_cnt"], "wait_days_inferred:", a["oldest_wait_days_inferred"])
print("redflush:", rf["redflush"])
print("by_cust:", rf["by_cust"])
print("cross_cust same_id:", rf["same_id_groups_cross_cust"])
print("scenario daily_avg:", d["daily_avg_amt"], "extrap31:", d["extrapolated_31d_linear"], "ratio:", d["ratio_to_30666"])
