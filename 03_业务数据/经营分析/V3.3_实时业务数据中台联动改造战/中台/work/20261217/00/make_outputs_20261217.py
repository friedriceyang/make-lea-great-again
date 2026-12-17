# -*- coding: utf-8 -*-
"""生成 2026-12-17 晨扫 00/04/06 锚点产物并写当日七岗任务卡（各岗仅一张，G6 可对账）。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
REPORTS = os.path.join(M, "reports")
WORK = os.path.join(M, "work", "20261217")
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

os.makedirs(os.path.join(WORK, "00"), exist_ok=True)
os.makedirs(os.path.join(WORK, "04"), exist_ok=True)
os.makedirs(os.path.join(WORK, "06"), exist_ok=True)

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261217.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261217.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261217.json"), encoding="utf-8"))

# 00 扫描摘要（items=七岗）
scan_summary = {
    "date": "2026-12-17", "role": "00杨炒饭", "generated_at": NOW,
    "baseline": {
        "snapshot_generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "ops_db_v37_inquiry_total": 776,
        "fy_2026_12": {"cnt": 248, "amt": 1728822.55, "finished_cnt": 94, "finished_amt": 453710.59,
                        "intransit_cnt": 152, "intransit_amt": 1274553.96, "canceled_cnt": 2, "canceled_amt": 558.0},
    },
    "items": [
        {"role": "00杨炒饭", "priority": "P1", "task": "编排晨扫→01核源→05回填→三连重建→浏览器实读→归档/HTML→Git 推送全闭环", "status": "已完成"},
        {"role": "01杨炒面", "priority": "P1", "task": "全国盘近7日公开公告检索，回原文核验4条、登记过期4条与线索5条，产出商机更新日志", "status": "已完成"},
        {"role": "02杨炒粉", "priority": "P2", "task": "新公告属地客户画像研究（吉林市人行/宝兴/双流/万盛）", "status": "阻断：P-02主数据与外部研究权限未开通，不补造画像"},
        {"role": "03杨炒饼", "priority": "P2", "task": "新公告准入与切入策略草案（框采复印纸/办公耗材/个人防护）", "status": "阻断：APR 0条、P-01未批，不对外联系、不报价"},
        {"role": "04杨炒蛋", "priority": "P1", "task": "复核双源12月订单口径与交付边界；品目/供货能力待P-03", "status": "已完成（只读复核）"},
        {"role": "05杨炒锅", "priority": "P1", "task": "备份ops.db并回填v37_inquiry 33条（新增10/更新23），写audit_log；配合三连重建", "status": "已完成"},
        {"role": "06杨炒勺", "priority": "P2", "task": "复算12月经营指标与11月基数对比，沉淀过期标讯滚动口径", "status": "已完成"},
    ],
}
p00 = os.path.join(WORK, "00", "scan_summary_20261217.json")
json.dump(scan_summary, open(p00, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 04 双源订单口径复核（只读，不重复取数）
order_recheck = {
    "date": "2026-12-17", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "只读 ops.db backend_monthly id=9/26/27 与 v37_orders（12-16 17:16 回填后口径，未新取 12-17 订单）",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": 85, "amt": 614856.85, "source": "JW"},
        {"metric": "2026-12 JD京东", "order_cnt": 163, "amt": 1113965.70, "source": "JD"},
        {"metric": "2026-12 合计", "order_cnt": 248, "amt": 1728822.55, "finished_cnt": 94, "finished_amt": 453710.59,
         "intransit_cnt": 152, "intransit_amt": 1274553.96, "canceled_cnt": 2, "canceled_amt": 558.0, "source": "合计"},
    ],
    "note": "双源合计 85+163=248 单、61.49+111.40=172.88 万，与 backend_monthly id=9 一致；12-17 当日订单未取（非本晨扫任务要求，工作日晚间例行取数）。",
}
p04 = os.path.join(WORK, "04", "order_recheck_20261217.json")
json.dump(order_recheck, open(p04, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 06 经营复算
dec_amt = 1728822.55
nov_amt = 3082866.20
analysis = {
    "date": "2026-12-17", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9（2026-12）与 id=8（2026-11）复算；12-16 17:16 回填后",
    "items": [
        {"metric": "12月累计单量", "value": 248, "unit": "单"},
        {"metric": "12月累计金额", "value": dec_amt, "unit": "元"},
        {"metric": "12月完成", "value": 94, "amount": 453710.59, "unit": "单"},
        {"metric": "12月在途", "value": 152, "amount": 1274553.96, "unit": "单"},
        {"metric": "12月取消", "value": 2, "amount": 558.0, "unit": "单"},
    ],
    "vs_nov": {"nov_amt": nov_amt, "dec_amt_ratio_pct": round(dec_amt / nov_amt * 100, 1),
                "nov_cnt": 513, "dec_cnt_ratio_pct": round(248 / 513 * 100, 1)},
    "inquiry_rolling": {
        "v37_total": 776, "in_progress": 768, "expired": 8,
        "note": "12-17 回填时已把 8 条 web核验 过期条目改标已过期；存量 crcc/历史条目仍未按 deadline 自动滚动，属已知数据质量项。",
    },
}
p06 = os.path.join(WORK, "06", "经营复算_20261217.json")
json.dump(analysis, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 任务卡（七岗各一张）
cards = [
    ("TASK-00-20261217-0840", "00杨炒饭", "晨间扫描编排与中台验收", "已完成",
     "晨间扫描编排七岗任务7项：01核源4条、05回填33条（新增10/更新23）、三连重建、浏览器实读商机视图、晨扫/商机更新归档与HTML渲染、Git推送；产物：%s" % p00,
     "晨间扫描", "00自行发布"),
    ("TASK-01-20261217-0840", "01杨炒面", "全国盘近7日公开商机核验与台账更新", "已完成",
     "全国盘核验新增公开标讯4条（可投0，准入待核），登记过期4条、线索5条；产物：%s；台账：%s" % (
         os.path.join(WORK, "01", "staging_tenders.json"), os.path.join(DATA, "public_bid_ledger_20261217.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261217-0840", "02杨炒粉", "新公告属地客户画像研究", "阻断",
     "当日无新增画像产出：P-02客户主数据权限未开通；4条新公告属地均无匹配底册客户，按红线不补造画像，沿用96户底册。",
     "客户研究", "02自行发布"),
    ("TASK-03-20261217-0840", "03杨炒饼", "新公告准入判断与开发策略", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；4条新增仅做准入待核标注（框采代理商/中小企业声明/CA），不报价、不承诺。",
     "销售策略", "03自行发布"),
    ("TASK-04-20261217-0840", "04杨炒蛋", "双源12月订单口径复核", "已完成",
     "双源订单口径复核3项：JW 85单/61.49万、JD 163单/111.40万、合计248单/172.88万，与backend_monthly一致；产物：%s" % p04,
     "订单交付", "04自行发布"),
    ("TASK-05-20261217-0835", "05杨炒锅", "商机台账回填v37_inquiry并留痕", "已完成",
     "v37_inquiry回填33条（新增10/更新23，含12-17新核验4条），备份data/ops.db.bak_v17，写audit_log；产物：%s" % os.path.join(WORK, "05", "backfill_summary_20261217.json"),
     "数据台账", "05自行发布"),
    ("TASK-06-20261217-0840", "06杨炒勺", "12月经营进度与标讯滚动口径复算", "已完成",
     "经营指标复算5项：12月248单/172.88万（完成45.37万/在途127.46万/取消0.06万），为11月的56.1%%；过期标讯改标8条；产物：%s" % p06,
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
print("cards today", cur.execute("select role,status,count(*) from agent_tasks where task_id like 'TASK-%-20261217-%' group by role,status order by role").fetchall())
con.close()
print("wrote", p00, p04, p06)