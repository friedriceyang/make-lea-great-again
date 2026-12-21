# -*- coding: utf-8 -*-
"""2026-12-21 下午经营简报辅助：04口径复核、06经营复算、下午岗任务卡。"""
import datetime
import json
import os
import sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
W17 = os.path.join(ZT, "work", "20261221", "17")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
os.makedirs(os.path.join(ZT, "work", "20261221", "04"), exist_ok=True)
os.makedirs(os.path.join(ZT, "work", "20261221", "06"), exist_ok=True)

con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
dec = con.execute("select * from backend_monthly where id=9").fetchone()
jw = con.execute("select * from backend_monthly where id=26").fetchone()
jd = con.execute("select * from backend_monthly where id=27").fetchone()
nov = con.execute("select * from backend_monthly where id=8").fetchone()
dedup = con.execute("""SELECT COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM (
    SELECT order_code, amount, ROW_NUMBER() OVER (PARTITION BY order_code ORDER BY order_date) rn
    FROM v37_orders WHERE period='2026-12') WHERE rn=1""").fetchone()
by_date = con.execute("""SELECT order_date, COUNT(*) cnt, ROUND(SUM(amount),2) amt FROM (
    SELECT order_code, order_date, amount, ROW_NUMBER() OVER (PARTITION BY order_code ORDER BY order_date) rn
    FROM v37_orders WHERE period='2026-12') WHERE rn=1 GROUP BY order_date ORDER BY order_date""").fetchall()
con.close()
pull = json.load(open(os.path.join(W17, "g3_orders_pull_20261221.json"), encoding="utf-8"))
an = json.load(open(os.path.join(W17, "analyze_pull_20261221.json"), encoding="utf-8"))
bf = json.load(open(os.path.join(W17, "backfill_summary_20261221.json"), encoding="utf-8"))
ev = json.load(open(os.path.join(W17, "jw_sales_evidence_20261221.json"), encoding="utf-8"))

m04 = {
    "date": "2026-12-21", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "G采通后台只读拉取（JW+JD，salespersonId=110）并与 ops.db 回填后口径复核",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": jw["order_cnt"], "amt": jw["amt"]},
        {"metric": "2026-12 JD京东", "order_cnt": jd["order_cnt"], "amt": jd["amt"]},
        {"metric": "2026-12 合计", "order_cnt": dec["order_cnt"], "amt": dec["amt"],
         "finished_cnt": dec["finished_cnt"], "finished_amt": dec["finished_amt"],
         "intransit_cnt": dec["intransit_cnt"], "intransit_amt": dec["intransit_amt"],
         "canceled_cnt": dec["canceled_cnt"], "canceled_amt": dec["canceled_amt"]},
        {"metric": "本轮新增", "order_cnt": bf["inserted_count"], "amt": bf["new_amount_sum"]},
        {"metric": "12-21当日", "order_cnt": bf["by_date"]["2026-12-21"]["cnt"],
         "amt": bf["by_date"]["2026-12-21"]["amt"]},
    ],
    "pull": {"pulled_at": pull.get("pulled_at"), "jw_api_total": pull.get("jw_api_total"),
             "jd_api_total": pull.get("jd_api_total"), "jw_scanned": pull.get("jw_total_scanned"),
             "jd_scanned": pull.get("jd_total_scanned"),
             "jw_rows": len(pull.get("jw_orders", [])), "jd_rows": len(pull.get("jd_orders", [])),
             "jw_unique": an.get("jw_unique"), "jd_unique": an.get("jd_unique"),
             "jw_dups": an.get("jw_dups"), "db_only_codes": an.get("db_only_codes")},
    "note": "双源合计与 backend_monthly id=9 一致；新增34单中JW 5单sales姓名为空，原始接口salespersonId=110字段留证（%s），不按项目名推定；JW同单号20261218163648298001双金额取首行不重复入库。" % (
        os.path.join(W17, "jw_sales_evidence_20261221.json")),
    "sales_evidence": {"count_rows": ev["count"], "all_salesperson_id_110": ev["all_salesperson_id_110"],
                       "file": os.path.join(W17, "jw_sales_evidence_20261221.json")},
}
p04 = os.path.join(ZT, "work", "20261221", "04", "order_recheck_20261221_1714.json")
json.dump(m04, open(p04, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

intransit_amt = round(dec["amt"] - dec["finished_amt"] - dec["canceled_amt"], 2)
m06 = {
    "date": "2026-12-21", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9/26/27 与 v37_orders 2026-12 去重整单口径（17:14回填后）",
    "items": [
        {"metric": "12月累计单量", "value": dec["order_cnt"], "unit": "单"},
        {"metric": "12月累计金额", "value": dec["amt"], "unit": "元"},
        {"metric": "12月完成", "value": dec["finished_cnt"], "amount": dec["finished_amt"], "unit": "单"},
        {"metric": "12月在途", "value": dec["intransit_cnt"], "amount": intransit_amt, "unit": "单"},
        {"metric": "12月取消", "value": dec["canceled_cnt"], "amount": dec["canceled_amt"], "unit": "单"},
    ],
    "dedup_check": {"cnt": dedup["cnt"], "amt": dedup["amt"], "matches_backend": abs((dedup["amt"] or 0) - dec["amt"]) < 0.01},
    "by_source": {
        "JW": {"cnt": jw["order_cnt"], "amt": jw["amt"]},
        "JD": {"cnt": jd["order_cnt"], "amt": jd["amt"]},
    },
    "delta_vs_morning": {"cnt": bf["inserted_count"], "amt": bf["new_amount_sum"],
                         "amt_pct": round(bf["new_amount_sum"] / bf["dec_before"]["amt"] * 100, 1)},
    "by_date_new": bf["by_date"],
    "ratios": {
        "finished_pct": round(dec["finished_amt"] / dec["amt"] * 100, 1),
        "intransit_pct": round(intransit_amt / dec["amt"] * 100, 1),
        "canceled_pct": round(dec["canceled_amt"] / dec["amt"] * 100, 2),
    },
    "vs_nov": {
        "nov_total_amt": nov["amt"], "nov_total_cnt": nov["order_cnt"],
        "dec_amt_ratio_pct": round(dec["amt"] / nov["amt"] * 100, 1),
        "dec_cnt_ratio_pct": round(dec["order_cnt"] / nov["order_cnt"] * 100, 1),
    },
    "fy": None,
    "daily": [{"date": r["order_date"], "cnt": r["cnt"], "amt": r["amt"]} for r in by_date],
}
p06 = os.path.join(ZT, "work", "20261221", "06", "经营复算_20261221_1714.json")
json.dump(m06, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cards = [
    ("TASK-00-20261221-1715", "00杨炒饭", "统筹17点经营简报并完成三连重建与验收", "已完成",
     "统筹下午经营简报：新增34单回填后12月307单/¥2,603,721.16；完成备份、回填、三连重建、验收与归档；产物：%s" % (
         os.path.join(W17, "backfill_summary_20261221.json")),
     "日报流水线", "00自行发布"),
    ("TASK-01-20261221-1715", "01杨炒面", "晨间全国盘标讯核验与个人版炒面日报", "已完成",
     "晨间回原文核验新增在期9条（可投0、准入待核）、过期16条、线索10条；个人版日报有效标讯49条、热点12条；产物：%s；%s" % (
         os.path.join(ZT, "data", "inquiry_collect_20261221.json"), os.path.join(ZT, "reports", "炒面日报_20261221.html")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261221-1715", "02杨炒粉", "下午订单客户归属与新单客户画像核对", "阻断",
     "当日无新增画像产出：P-02客户主数据与外部研究权限未开通；新增34单仅做既有客户/服务商字段留证，不补造画像。",
     "客户研究", "02自行发布"),
    ("TASK-03-20261221-1715", "03杨炒饼", "下午新单与标讯的销售动作授权核对", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；不对外联系、不报价、不承诺供货与交期。",
     "销售策略", "03自行发布"),
    ("TASK-04-20261221-1703", "04杨炒蛋", "G采通双源取12月订单至12-21", "已完成",
     "完成G采通JW军网+JD京东双源取数（salespersonId=110）：较库新增34单/¥504,312.72；JW 112行/107唯一、JD 198行/198唯一；JW 5单sales姓名空但原始salespersonId=110字段留证；产物：%s；%s；%s" % (
         os.path.join(W17, "backfill_summary_20261221.json"), os.path.join(W17, "g3_orders_pull_20261221.json"), os.path.join(W17, "jw_sales_evidence_20261221.json")),
     "订单交付", "04自行发布"),
    ("TASK-05-20261221-1714", "05杨炒锅", "12月双源订单增量回填34单并三连重建", "已完成",
     "完成34单/¥504,312.72增量回填（v37_orders 2,778→2,812行），12月307单/¥2,603,721.16；备份ops.db.bak_20261221_171418；产物：%s" % (
         os.path.join(W17, "backfill_summary_20261221.json")),
     "数据台账", "05自行发布"),
    ("TASK-06-20261221-1715", "06杨炒勺", "12月经营指标复算与11月进度对比", "已完成",
     "完成5项指标复算：12月307单/¥2,603,721.16，完成94单/¥453,710.59，在途211单/¥2,149,452.57，取消2单/¥558.00；产物：%s" % p06,
     "经营复盘", "06自行发布"),
]
con = sqlite3.connect(DB)
cur = con.cursor()
for tid, role, title, status, result, rel_card, source in cards:
    old = cur.execute("select task_id from agent_tasks where task_id=?", (tid,)).fetchone()
    if old:
        cur.execute("""update agent_tasks set role=?,title=?,status=?,result=?,related_card=?,source=?,updated_at=? where task_id=?""",
                    (role, title, status, result, rel_card, source, NOW, tid))
    else:
        cur.execute("""insert into agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
                       values(?,?,?,?,?,?,?,?,?,?)""",
                    (tid, role, title, status, result, "", rel_card, source, NOW, NOW))
con.commit()
print("cards today", cur.execute("select role,count(*) from agent_tasks where date(updated_at)='2026-12-21' group by role order by role").fetchall())
con.close()
print("06", p06, "items", len(m06["items"]), "12月", dec["order_cnt"], dec["amt"], "JW", jw["order_cnt"], jw["amt"], "JD", jd["order_cnt"], jd["amt"])