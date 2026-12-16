# -*- coding: utf-8 -*-
"""2026-12-16 日报辅助：生成05增量清单、06经营复算及七岗任务卡。"""
import json, os, sqlite3, datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(M, "data", "ops.db")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 05 增量清单（items 数组=32，供任务卡对账）
diff = json.load(open(os.path.join(M, "work", "20261216", "17", "backfill_diff_20261216_1705.json"), encoding="utf-8"))
manifest = {
    "date": "2026-12-16",
    "role": "05杨炒锅",
    "task": "12月双源订单增量回填与三连重建",
    "source": diff["source"],
    "backup": diff["backup"],
    "inserted_count": diff["inserted_count"],
    "new_amount_sum": diff["new_amount_sum"],
    "dec_before": diff["dec_before"],
    "dec_after": diff["dec_after"],
    "by_source": diff["by_source"],
    "items": [
        {"order_code": x[0], "source": x[1], "order_date": x[2], "amount": x[3], "sales": x[4]}
        for x in diff["inserted"]
    ],
}
p05 = os.path.join(M, "work", "20261216", "17", "backfill_summary_20261216.json")
json.dump(manifest, open(p05, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 06 经营复算
os.makedirs(os.path.join(M, "work", "20261216", "06"), exist_ok=True)
m06 = {
    "date": "2026-12-16",
    "role": "06杨炒勺",
    "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9 与 v37_orders 2026-12 实算",
    "items": [
        {"metric": "12月累计单量", "value": 248, "unit": "单"},
        {"metric": "12月累计金额", "value": 1728822.55, "unit": "元"},
        {"metric": "完成单量与金额", "value": 94, "amount": 453710.59, "unit": "单"},
        {"metric": "在途单量与金额", "value": 152, "amount": 1274553.96, "unit": "单"},
        {"metric": "取消单量与金额", "value": 2, "amount": 558.0, "unit": "单"},
    ],
    "ratios": {
        "finished_pct": round(453710.59 / 1728822.55 * 100, 1),
        "intransit_pct": round(1274553.96 / 1728822.55 * 100, 1),
        "canceled_pct": round(558.0 / 1728822.55 * 100, 2),
    },
    "vs_nov": {
        "nov_total_amt": 3082866.20,
        "dec_amt_ratio_pct": round(1728822.55 / 3082866.20 * 100, 1),
        "nov_total_cnt": 513,
        "dec_cnt_ratio_pct": round(248 / 513 * 100, 1),
    },
}
p06 = os.path.join(M, "work", "20261216", "06", "经营复算_20261216.json")
json.dump(m06, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 七岗任务卡（每岗当日一张）
cards = [
    ("TASK-00-20261216-1718", "00杨炒饭", "统筹晨扫与17点经营简报全流程", "已完成",
     "晨间扫描与17点日报流水线编排完成：只读核库与 Git，组织订单取数/BI/回填/验收/归档；产物：%s" % os.path.join(M, "reports", "晨间扫描_20261216.md"),
     "日报流水线", "00自行发布"),
    ("TASK-01-20261216-1718", "01杨炒面", "全国盘商机核验与台账更新", "已完成",
     "回原文核验新增5条（可投0）、更正1条、登记过期/购标关闭4条与线索6组；产物：%s；台账：%s" % (
         os.path.join(M, "reports", "商机更新_20261216.md"), os.path.join(M, "data", "public_bid_ledger_20261216.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261216-1718", "02杨炒粉", "客户画像与需求核实", "阻断",
     "当日无新增客户研究产出：P-02客户主数据与相关权限未开通，红冲凭证权限不足；按红线不补造画像，沿用既有底册，列为阻断。",
     "客户研究", "02自行发布"),
    ("TASK-03-20261216-1718", "03杨炒饼", "客户开发策略与外联授权", "阻断",
     "当日未做外部联系：APR审批0条、P-01授权未批；仅保留在期商机匹配口径（剔除已截止4条，在期4条/4户），未新增对外策略卡。",
     "销售策略", "03自行发布"),
    ("TASK-04-20261216-1705", "04杨炒蛋", "G采通双源取12月订单至12-16", "已完成",
     "17:04完成G采通JW军网+JD京东双源取数（salespersonId=110），返回JW87行/JD162行，台账去重247单；取数留证：%s" % (
         os.path.join(M, "work", "20261216", "17", "g3_orders_pull_20261216_1700.json")),
     "订单交付", "04自行发布"),
    ("TASK-05-20261216-1716", "05杨炒锅", "12月双源订单回填并三连重建验收", "已完成",
     "增量回填32单，实测32条：%s；回填后12月248单/¥1,728,822.55；备份 data/ops.db.bak_v16，backend_monthly id=9/26/27 已重算。" % p05,
     "数据台账", "05自行发布"),
    ("TASK-06-20261216-1718", "06杨炒勺", "12月经营指标复算", "已完成",
     "完成经营复算5项：12月248单/¥1,728,822.55，完成94单/¥453,710.59，在途152单/¥1,274,553.96，取消2单/¥558.00；产物：%s" % p06,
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
print("inserted cards", cur.execute("select role,count(*) from agent_tasks where date(updated_at)='2026-12-16' group by role").fetchall())
con.close()
print("05 manifest", p05, "items", len(manifest["items"]))
print("06 metrics", p06, "items", len(m06["items"]))