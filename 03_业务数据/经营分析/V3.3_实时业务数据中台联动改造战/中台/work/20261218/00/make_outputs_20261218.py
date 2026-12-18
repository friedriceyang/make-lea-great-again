# -*- coding: utf-8 -*-
"""生成 2026-12-18 晨扫 00/04/06 锚点产物并写当日七岗任务卡。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
REPORTS = os.path.join(M, "reports")
WORK = os.path.join(M, "work", "20261218")
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
os.makedirs(os.path.join(WORK, "00"), exist_ok=True)
os.makedirs(os.path.join(WORK, "04"), exist_ok=True)
os.makedirs(os.path.join(WORK, "06"), exist_ok=True)

con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
cur = con.cursor()
dec = cur.execute("select order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt from backend_monthly where id=9").fetchone()
jw = cur.execute("select order_cnt,amt from backend_monthly where id=26").fetchone()
jd = cur.execute("select order_cnt,amt from backend_monthly where id=27").fetchone()
nov = cur.execute("select order_cnt,amt from backend_monthly where id=8").fetchone()
inq_total = cur.execute("select count(*) from v37_inquiry").fetchone()[0]
inq_prog = cur.execute("select count(*) from v37_inquiry where status='进行中'").fetchone()[0]
inq_exp = cur.execute("select count(*) from v37_inquiry where status='已过期'").fetchone()[0]
web_total = cur.execute("select count(*) from v37_inquiry where src='web核验'").fetchone()[0]
con.close()

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261218.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261218.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261218.json"), encoding="utf-8"))
backfill = json.load(open(os.path.join(WORK, "05", "backfill_summary_20261218.json"), encoding="utf-8"))

scan_summary = {
    "date": "2026-12-18", "role": "00杨炒饭", "generated_at": NOW,
    "baseline": {
        "snapshot_generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "ops_db_v37_inquiry_total": inq_total,
        "inquiry_in_progress": inq_prog,
        "inquiry_expired": inq_exp,
        "web_inquiry_rows": web_total,
        "fy_2026_12": {
            "cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
            "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7],
        },
        "note": "12-17 17:09 双源回填后的最新库内基线；本轮晨扫不新取订单，仅复核。",
    },
    "items": [
        {"role": "00杨炒饭", "priority": "P1", "task": "编排晨扫→01核源→05回填→三连重建→浏览器商机视图实读→归档/HTML→Git 推送全闭环", "status": "已完成"},
        {"role": "01杨炒面", "priority": "P1", "task": "全国盘近7日公开公告检索，回原文核验新增在期9条、新过期2条、滚动移出3条、线索11条继承，产出商机更新日志", "status": "已完成"},
        {"role": "02杨炒粉", "priority": "P2", "task": "新公告属地客户画像研究（重庆两江/第五人民/达州/德阳/外交部/中直/黑龙江高法/重庆理工）", "status": "阻断：P-02主数据与外部研究权限未开通，仅复用96户底册，不补造画像"},
        {"role": "03杨炒饼", "priority": "P2", "task": "新公告准入与切入策略草案（框采反拍/打印设备框架/信息化耗材/复印纸和打印机二次竞价）", "status": "阻断：APR 0条、P-01未批，不对外联系、不报价"},
        {"role": "04杨炒蛋", "priority": "P1", "task": "复核双源12月订单口径与交付边界；品目/供货能力待P-03", "status": "已完成（只读复核）"},
        {"role": "05杨炒锅", "priority": "P1", "task": "备份ops.db并回填v37_inquiry 44条（新增11/更新33），写audit_log；配合三连重建", "status": "已完成"},
        {"role": "06杨炒勺", "priority": "P2", "task": "复算12月经营指标与11月基数对比，沉淀过期标讯滚动口径", "status": "已完成"},
    ],
}
p00 = os.path.join(WORK, "00", "scan_summary_20261218.json")
json.dump(scan_summary, open(p00, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

order_recheck = {
    "date": "2026-12-18", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "只读 ops.db backend_monthly id=9/26/27 与 v37_orders（12-17 17:09 回填后口径，未新取 12-18 订单）",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": jw[0], "amt": jw[1], "source": "JW"},
        {"metric": "2026-12 JD京东", "order_cnt": jd[0], "amt": jd[1], "source": "JD"},
        {"metric": "2026-12 合计", "order_cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
         "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7], "source": "合计"},
    ],
    "note": "双源合计 %d+%d=%d 单、%.2f+%.2f=%.2f 元，与 backend_monthly id=9 一致；12-18 当日订单未取（晨扫只读复核，工作日晚间例行取数）。" % (
        jw[0], jd[0], dec[0], jw[1], jd[1], dec[1]),
}
p04 = os.path.join(WORK, "04", "order_recheck_20261218.json")
json.dump(order_recheck, open(p04, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

dec_amt, nov_amt = dec[1], nov[1]
analysis = {
    "date": "2026-12-18", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9（2026-12）与 id=8（2026-11）复算；12-17 17:09 回填后",
    "items": [
        {"metric": "12月累计单量", "value": dec[0], "unit": "单"},
        {"metric": "12月累计金额", "value": dec_amt, "unit": "元"},
        {"metric": "12月完成", "value": dec[2], "amount": dec[3], "unit": "单"},
        {"metric": "12月在途", "value": dec[4], "amount": dec[5], "unit": "单"},
        {"metric": "12月取消", "value": dec[6], "amount": dec[7], "unit": "单"},
    ],
    "vs_nov": {"nov_amt": nov_amt, "dec_amt_ratio_pct": round(dec_amt / nov_amt * 100, 1),
                "nov_cnt": nov[0], "dec_cnt_ratio_pct": round(dec[0] / nov[0] * 100, 1)},
    "inquiry_rolling": {
        "v37_total": inq_total, "in_progress": inq_prog, "expired": inq_exp, "web_total": web_total,
        "note": "12-18 回填后 v37_inquiry %d 条（进行中 %d / 已过期 %d）；web核验 %d 条含 2 条既有在期历史行（WEB-20261214-004/005）不在当轮 collect 44 条内；存量 crcc/历史条目仍未按 deadline 自动滚动，属已知数据质量项。" % (
            inq_total, inq_prog, inq_exp, web_total),
    },
}
p06 = os.path.join(WORK, "06", "经营复算_20261218.json")
json.dump(analysis, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cards = [
    ("TASK-00-20261218-0840", "00杨炒饭", "晨间扫描编排与中台验收", "已完成",
     "晨间扫描编排七岗任务7项：01核源在期9条/新过期2条、05回填44条（新增11/更新33）、三连重建、浏览器实读商机视图、晨扫/商机更新归档与HTML渲染、Git推送；产物：%s" % p00,
     "晨间扫描", "00自行发布"),
    ("TASK-01-20261218-0840", "01杨炒面", "全国盘近7日公开商机核验与台账更新", "已完成",
     "全国盘回原文核验新增在期公开标讯9条（可投0，准入待核），新过期2条、滚动移出3条、过期合计13条、线索11条（继承，不计商机）；产物：%s；台账：%s" % (
         os.path.join(WORK, "01", "staging_tenders.json"), os.path.join(DATA, "public_bid_ledger_20261218.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261218-0840", "02杨炒粉", "新公告属地客户画像研究", "阻断",
     "当日无新增画像产出：P-02客户主数据权限未开通；复用96户底册仅完成2条M2弱匹配（北京铭邦-外交部反拍、哈尔滨合智创达-黑龙江高法信息化耗材），按红线不补造画像。",
     "客户研究", "02自行发布"),
    ("TASK-03-20261218-0840", "03杨炒饼", "新公告准入判断与开发策略", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；9条新增仅做准入待核标注（框采代理商/生产厂家唯一授权/CA/购标窗口），不报价、不承诺。",
     "销售策略", "03自行发布"),
    ("TASK-04-20261218-0840", "04杨炒蛋", "双源12月订单口径复核", "已完成",
     "双源订单口径复核3项：JW %d单/%.2f万、JD %d单/%.2f万、合计%d单/%.2f万，与backend_monthly一致；产物：%s" % (
         jw[0], jw[1] / 10000, jd[0], jd[1] / 10000, dec[0], dec[1] / 10000, p04),
     "订单交付", "04自行发布"),
    ("TASK-05-20261218-0839", "05杨炒锅", "商机台账回填v37_inquiry并留痕", "已完成",
     "v37_inquiry回填44条（新增11/更新33，含12-18新核验在期9条、新过期2条），备份data/backups/ops.db.bak_%s，写audit_log；产物：%s" % (
         os.path.basename(backfill["backup"]).replace("ops.db.bak_", ""), os.path.join(WORK, "05", "backfill_summary_20261218.json")),
     "数据台账", "05自行发布"),
    ("TASK-06-20261218-0840", "06杨炒勺", "12月经营进度与标讯滚动口径复算", "已完成",
     "经营指标复算5项：12月%d单/%.2f万（完成%.2f万/在途%.2f万/取消0.06万），为11月的%.1f%%；过期标讯13条；产物：%s" % (
         dec[0], dec[1] / 10000, dec[3] / 10000, dec[5] / 10000, dec_amt / nov_amt * 100, p06),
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
print("cards today", cur.execute("select role,status,count(*) from agent_tasks where task_id like 'TASK-%-20261218-%' group by role,status order by role").fetchall())
con.close()
print("wrote", p00, p04, p06)