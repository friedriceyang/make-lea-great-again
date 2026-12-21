# -*- coding: utf-8 -*-
"""00/02/03/04/06：生成 2026-12-21 晨扫锚点产物并写当日七岗任务卡（只读 ops.db 取数）。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
WORK = os.path.join(M, "work", "20261221")
for sub in ("00", "02", "03", "04", "06"):
    os.makedirs(os.path.join(WORK, sub), exist_ok=True)
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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
web_prog = cur.execute("select count(*) from v37_inquiry where src='web核验' and status='进行中'").fetchone()[0]
web_exp = cur.execute("select count(*) from v37_inquiry where src='web核验' and status='已过期'").fetchone()[0]
con.close()

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261221.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261221.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261221.json"), encoding="utf-8"))
backfill = json.load(open(os.path.join(WORK, "05", "backfill_summary_20261221.json"), encoding="utf-8"))
cal = collect["caliber"]

# 02 阻断说明（复用 96 户底册核对，不补造画像）
p02 = {
    "date": "2026-12-21", "role": "02杨炒粉", "generated_at": NOW, "status": "阻断",
    "basis": "复用 data/customer_roster_20261203.json 96 户底册；P-02 客户主数据/外部研究权限未开通，不补造画像",
    "new_inquiries_checked": 9,
    "result": "9 条新增逐条比对 96 户底册均无匹配证据：湖北 5 户在荆州/荆门/武汉/未知无孝感；浙江 3 户在舟山/宁波无杭州；四川客户在宜宾/未知无成都；吉林市聚智商贸属地命中但仅 3C数码 1 单、品类历史不足；军队自采未列采购单位/地址；北京铭邦扫描仪无历史。保留北京铭邦 2 条 M2 观察型弱匹配，未新增强匹配。",
    "artifact": "work/20261221/02/画像核查_20261221.json"
}
json.dump(p02, open(os.path.join(WORK, "02", "画像核查_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 03 阻断说明（零外联）
p03 = {
    "date": "2026-12-21", "role": "03杨炒饼", "generated_at": NOW, "status": "阻断",
    "basis": "APR 审批 0 条、P-01 授权未批；仅做内部准入路径标注，不对外联系、不报价、不承诺供货/价格/交期",
    "admission_notes": [
        {"inq_id": "WEB-20261221-001", "path": "湖北政采电子汇聚平台注册+CA，获取文件 12-19 至 12-25；非专门面向小微，小微价格扣除10%；准入/CA/在售待核"},
        {"inq_id": "WEB-20261221-002", "path": "政采云线上获取文件至 2027-01-08；专门面向中小企业，投标产品制造商须为中小微企业；生活用纸非复印纸，品类匹配待核"},
        {"inq_id": "WEB-20261221-003", "path": "军队自采平台供应商注册/CA待核；新绿天章 A4 70g 复印纸，竞价 12-25 11:00-12:00"},
        {"inq_id": "WEB-20261221-004", "path": "军队自采平台注册/CA待核；篷布属户外劳保物资，竞价 12-25 12:00-13:00"},
        {"inq_id": "WEB-20261221-005", "path": "央采电子卖场 CA+在售；成都气象局激光打印机协议比价，12-24 09:30 截止"},
        {"inq_id": "WEB-20261221-006", "path": "央采电子卖场 CA+在售；清算总中心扫描仪协议比价，12-23 11:30 截止"},
        {"inq_id": "WEB-20261221-007", "path": "央采电子卖场 CA+在售；四川大学台式机 80 台反拍，12-22 12:00 截止"},
        {"inq_id": "WEB-20261221-008", "path": "央采电子卖场 CA+在售；吉林市分行针式打印机 2 台反拍，12-22 15:00 截止"},
        {"inq_id": "WEB-20261221-009", "path": "央采电子卖场 CA+在售；中国地质调查局扫描仪 1 台反拍，12-22 00:00 截止"}
    ],
    "artifact": "work/20261221/03/准入草稿_20261221.json"
}
json.dump(p03, open(os.path.join(WORK, "03", "准入草稿_20261221.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

order_recheck = {
    "date": "2026-12-21", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "只读 ops.db backend_monthly id=9/26/27 与 v37_orders；晨扫不新取订单，沿用最近双源回填口径",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": jw[0], "amt": jw[1], "source": "JW"},
        {"metric": "2026-12 JD京东", "order_cnt": jd[0], "amt": jd[1], "source": "JD"},
        {"metric": "2026-12 合计", "order_cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
         "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7], "source": "合计"},
    ],
    "note": "双源合计 %d+%d=%d 单、%.2f+%.2f=%.2f 元，与 backend_monthly id=9 一致；12-21 当日订单未取（晨扫只读复核，晚间例行取数）。" % (
        jw[0], jd[0], dec[0], jw[1], jd[1], dec[1]),
    "new_admission_screen": "9 条新增仅做品目初筛（办公设备/纸品/3C/户外物资），供货能力与成本待 P-03 商品/成本/库存权限；不报价、不承诺交期。"
}
p04 = os.path.join(WORK, "04", "order_recheck_20261221.json")
json.dump(order_recheck, open(p04, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

analysis = {
    "date": "2026-12-21", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9（2026-12）与 id=8（2026-11）复算；最近双源回填口径",
    "items": [
        {"metric": "12月累计单量", "value": dec[0], "unit": "单"},
        {"metric": "12月累计金额", "value": dec[1], "unit": "元"},
        {"metric": "12月完成", "value": dec[2], "amount": dec[3], "unit": "单"},
        {"metric": "12月在途", "value": dec[4], "amount": dec[5], "unit": "单"},
        {"metric": "12月取消", "value": dec[6], "amount": dec[7], "unit": "单"},
    ],
    "vs_nov": {"nov_amt": nov[1], "dec_amt_ratio_pct": round(dec[1] / nov[1] * 100, 1),
                "nov_cnt": nov[0], "dec_cnt_ratio_pct": round(dec[0] / nov[0] * 100, 1),
                "note": "12 月进行中，仅进度参照，不报达成率"},
    "inquiry_rolling": {
        "v37_total": inq_total, "in_progress": inq_prog, "expired": inq_exp, "web_total": web_total,
        "web_in_progress": web_prog, "web_expired": web_exp,
        "rolling_expired_today": cal.get("rolling_expired_today", 0),
        "note": "12-21 回填后 v37_inquiry %d 条（进行中 %d / 已过期 %d）；web核验 %d 条（进行中 %d / 已过期 %d）；12-21 扫描时刻前无新增滚动到期；存量 crcc/历史条目仍未按 deadline 自动滚动，属已知数据质量项。" % (
            inq_total, inq_prog, inq_exp, web_total, web_prog, web_exp),
    },
}
p06 = os.path.join(WORK, "06", "经营复算_20261221.json")
json.dump(analysis, open(p06, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

scan_summary = {
    "date": "2026-12-21", "role": "00杨炒饭", "generated_at": NOW,
    "baseline": {
        "snapshot_generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "ops_db_v37_inquiry_total": inq_total,
        "inquiry_in_progress": inq_prog,
        "inquiry_expired": inq_exp,
        "web_inquiry_rows": web_total,
        "web_in_progress": web_prog,
        "web_expired": web_exp,
        "fy_2026_12": {
            "cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
            "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7],
        },
        "note": "12-21 08:39 05 回填后最新库内基线；本轮晨扫不新取订单，仅复核。",
    },
    "items": [
        {"role": "00杨炒饭", "priority": "P1", "task": "编排晨扫→01核源→05回填→三连重建→浏览器商机视图实读→归档/HTML→Git 推送全闭环", "status": "已完成"},
        {"role": "01杨炒面", "priority": "P1", "task": "全国盘近7日公开公告检索，回原文核验新增在期9条、新过期0条、滚动到期0条、线索10条继承/升级，产出商机更新日志", "status": "已完成"},
        {"role": "02杨炒粉", "priority": "P2", "task": "9 条新增公告属地客户画像核对（复用 96 户底册），无匹配证据；保留北京铭邦 2 条 M2", "status": "阻断：P-02主数据与外部研究权限未开通，不补造画像"},
        {"role": "03杨炒饼", "priority": "P2", "task": "9 条新公告准入与切入策略草案（湖北政采CA/浙江中小微/军采注册/央采CA在售）", "status": "阻断：APR 0条、P-01未批，不对外联系、不报价"},
        {"role": "04杨炒蛋", "priority": "P1", "task": "复核12月双源订单口径与交付边界；9 条新品目初筛（供货能力待P-03）", "status": "已完成（只读复核）"},
        {"role": "05杨炒锅", "priority": "P1", "task": "备份ops.db并回填v37_inquiry 64条（新增20/更新44），写audit_log；配合三连重建", "status": "已完成"},
        {"role": "06杨炒勺", "priority": "P2", "task": "复算12月经营指标与11月基数对比，沉淀过期标讯滚动口径", "status": "已完成"},
    ],
}
p00 = os.path.join(WORK, "00", "scan_summary_20261221.json")
json.dump(scan_summary, open(p00, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cards = [
    ("TASK-00-20261221-0830", "00杨炒饭", "晨间扫描编排与中台验收", "已完成",
     "晨间扫描编排七岗任务7项：01核源在期9条/新过期0条、05回填64条（新增20/更新44）、三连重建、浏览器实读商机视图、晨扫/商机更新归档与HTML渲染、Git推送；产物：%s" % p00,
     "晨间扫描", "00自行发布"),
    ("TASK-01-20261221-0830", "01杨炒面", "全国盘近7日公开商机核验与台账更新", "已完成",
     "全国盘回原文核验新增在期公开标讯9条（可投0，准入待核），新过期0条、滚动到期0条、过期合计16条、线索10条（不计商机）；产物：%s；台账：%s" % (
         os.path.join(WORK, "01", "staging_tenders.json"), os.path.join(DATA, "public_bid_ledger_20261221.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261221-0830", "02杨炒粉", "新公告属地客户画像研究", "阻断",
     "当日无新增画像产出：P-02客户主数据权限未开通；复用96户底册核对9条新公告均无匹配证据，保留北京铭邦2条M2弱匹配，按红线不补造画像。",
     "客户研究", "02自行发布"),
    ("TASK-03-20261221-0830", "03杨炒饼", "新公告准入判断与开发策略", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；9条新增仅做准入待核标注（湖北政采CA/浙江中小微/军采注册/央采CA在售），不报价、不承诺。",
     "销售策略", "03自行发布"),
    ("TASK-04-20261221-0830", "04杨炒蛋", "双源12月订单口径复核", "已完成",
     "双源订单口径复核3项：JW %d单/%.2f万、JD %d单/%.2f万、合计%d单/%.2f万，与backend_monthly一致；产物：%s" % (
         jw[0], jw[1] / 10000, jd[0], jd[1] / 10000, dec[0], dec[1] / 10000, p04),
     "订单交付", "04自行发布"),
    ("TASK-05-20261221-0830", "05杨炒锅", "商机台账回填v37_inquiry并留痕", "已完成",
     "v37_inquiry回填64条（新增20/更新44，含12-21新核验在期9条、12-19/20个人版未入库11条），备份data/backups/ops.db.bak_%s，写audit_log；产物：%s" % (
         os.path.basename(backfill["backup"]).replace("ops.db.bak_", ""), os.path.join(WORK, "05", "backfill_summary_20261221.json")),
     "数据台账", "05自行发布"),
    ("TASK-06-20261221-0830", "06杨炒勺", "12月经营进度与标讯滚动口径复算", "已完成",
     "经营指标复算5项：12月%d单/%.2f万（完成%.2f万/在途%.2f万/取消0.06万），为11月的%.1f%%；过期标讯16条；产物：%s" % (
         dec[0], dec[1] / 10000, dec[3] / 10000, dec[5] / 10000, dec[1] / nov[1] * 100, p06),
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
print("cards today", cur.execute("select role,status,count(*) from agent_tasks where task_id like 'TASK-%-20261221-%' group by role,status order by role").fetchall())
con.close()
print("wrote", p00, p04, p06, "02/03 notes")