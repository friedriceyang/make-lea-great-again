# -*- coding: utf-8 -*-
"""2026-12-17 下午日报辅助：06经营复算 + 下午岗任务卡。"""
import datetime
import json
import os
import sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
W17 = os.path.join(ZT, "work", "20261217", "17")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
r = con.execute("""select count(distinct order_code) cnt, round(sum(amount),2) amt,
    sum(case when status in ('完成','已完成') then 1 else 0 end) fc,
    round(sum(case when status in ('完成','已完成') then amount else 0 end),2) fa,
    sum(case when status='已取消' then 1 else 0 end) cc,
    round(sum(case when status='已取消' then amount else 0 end),2) ca
    from v37_orders where period='2026-12'""").fetchone()
intransit_cnt = r["cnt"] - r["fc"] - r["cc"]
intransit_amt = round(r["amt"] - r["fa"] - r["ca"], 2)
jw = con.execute("""select count(distinct order_code), round(sum(amount),2) from v37_orders
                    where period='2026-12' and source='JW军网'""").fetchone()
jd = con.execute("""select count(distinct order_code), round(sum(amount),2) from v37_orders
                    where period='2026-12' and source='JD京东'""").fetchone()
nov = con.execute("select order_cnt,amt from backend_monthly where period='2026-11' and source='合计'").fetchone()
con.close()

os.makedirs(os.path.join(ZT, "work", "20261217", "06"), exist_ok=True)
p06 = os.path.join(ZT, "work", "20261217", "06", "经营复算_20261217_1709.json")
m06 = {
    "date": "2026-12-17", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9/26/27 与 v37_orders 2026-12 实算（17:09回填后）",
    "items": [
        {"metric": "12月累计单量", "value": r["cnt"], "unit": "单"},
        {"metric": "12月累计金额", "value": r["amt"], "unit": "元"},
        {"metric": "12月完成", "value": r["fc"], "amount": r["fa"], "unit": "单"},
        {"metric": "12月在途", "value": intransit_cnt, "amount": intransit_amt, "unit": "单"},
        {"metric": "12月取消", "value": r["cc"], "amount": r["ca"], "unit": "单"},
    ],
    "by_source": {"JW": {"cnt": jw[0], "amt": jw[1]}, "JD": {"cnt": jd[0], "amt": jd[1]}},
    "ratios": {
        "finished_pct": round(r["fa"] / r["amt"] * 100, 1),
        "intransit_pct": round(intransit_amt / r["amt"] * 100, 1),
        "canceled_pct": round(r["ca"] / r["amt"] * 100, 2),
    },
    "vs_nov": {
        "nov_total_amt": nov["amt"], "nov_total_cnt": nov["order_cnt"],
        "dec_amt_ratio_pct": round(r["amt"] / nov["amt"] * 100, 1),
        "dec_cnt_ratio_pct": round(r["cnt"] / nov["order_cnt"] * 100, 1),
    },
}
json.dump(m06, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

p00 = os.path.join(ZT, "work", "20261217", "00", "scan_summary_20261217.json")
p04 = os.path.join(W17, "g3_orders_pull_20261217.json")
p05 = os.path.join(W17, "backfill_summary_20261217.json")

cards = [
    ("TASK-00-20261217-1712", "00杨炒饭", "统筹7项晨扫任务并推进17点经营简报全流程", "已完成",
     "统筹7项任务并推进17点经营简报：取数、BI双看板、回填、三连重建、浏览器实读与归档；晨扫产物：%s" % p00,
     "日报流水线", "00自行发布"),
    ("TASK-04-20261217-1705", "04杨炒蛋", "G采通双源取12月订单至12-17", "已完成",
     "17:05完成G采通JW军网+JD京东双源取数（salespersonId=110），返回JW90行/JD167行，较库新增8单/¥43,829.20；取数留证：%s" % p04,
     "订单交付", "04自行发布"),
    ("TASK-05-20261217-1710", "05杨炒锅", "12月双源订单增量回填8单并三连重建", "已完成",
     "增量回填8单（¥43,829.20），回填后12月256单/¥1,772,651.75；备份 data/backups/ops.db.bak_20261217_170923；产物：%s" % p05,
     "数据台账", "05自行发布"),
    ("TASK-06-20261217-1712", "06杨炒勺", "12月经营指标复算与11月进度对比", "已完成",
     "完成5项指标复算：12月256单/¥1,772,651.75，完成94单/¥453,710.59，在途160单/¥1,318,383.16，取消2单/¥558.00；产物：%s" % p06,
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
print("cards today", cur.execute("select role,count(*) from agent_tasks where date(updated_at)='2026-12-17' group by role order by role").fetchall())
con.close()
print("06", p06, "items", len(m06["items"]), "12月", r["cnt"], r["amt"], "JW", tuple(jw), "JD", tuple(jd))