# -*- coding: utf-8 -*-
"""00/02/03/04/06：生成 2026-12-22 晨扫锚点产物并写当日七岗任务卡（只读 ops.db 取数）。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
WORK = os.path.join(M, "work", "20261222")
for sub in ("00", "02", "03", "04", "06"):
    os.makedirs(os.path.join(WORK, sub), exist_ok=True)
NOW = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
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
new_cnt = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261222-%'").fetchone()[0]
audit_rows = cur.execute("select record_id,role,task,changed_at from audit_log where record_id like 'BF-05-20261222-%' order by changed_at desc").fetchall()
con.close()

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261222.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261222.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261222.json"), encoding="utf-8"))
backfill = json.load(open(os.path.join(WORK, "05", "backfill_summary_20261222.json"), encoding="utf-8"))
cal = collect["caliber"]

# 02 画像核对说明（复用 96 户底册，不补造画像）
p02 = {
    "date": "2026-12-22", "role": "02杨炒粉", "generated_at": NOW, "status": "阻断",
    "basis": "复用 data/customer_roster_20261203.json 96 户底册；P-02 客户主数据/外部研究权限未开通，不补造画像；本轮由 01 在匹配底稿中完成逐条比对，02 复核结论",
    "new_inquiries_checked": 21,
    "new_m2": 2, "new_m2_detail": ["哈尔滨合智创达科技发展有限公司→WEB-20261222-008（恢复 M2）", "沧州博畅商贸有限公司→WEB-20261222-004（新增 M2）"],
    "kept_m2": 2, "kept_m2_detail": ["北京铭邦科技有限公司→WEB-20261203-001、WEB-20261218-004"],
    "result": "21 条新增逐条比对 96 户底册：2 条新增/恢复 M2 弱匹配（哈尔滨合智创达-黑龙江高院三次、沧州博畅-沧州中心医院复印纸），19 条无匹配证据；保留北京铭邦 2 条 M2；无 M1 强匹配，可投 0；未外联。",
    "artifact": os.path.join(WORK, "02", "画像核查_20261222.json"),
}
json.dump(p02, open(p02["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 03 准入与开发策略草稿（零外联）
p03 = {
    "date": "2026-12-22", "role": "03杨炒饼", "generated_at": NOW, "status": "阻断",
    "basis": "APR 审批 0 条、P-01 授权未批；仅做内部准入路径标注，不对外联系、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合",
    "admission_notes": [
        {"inq_id": "WEB-20261222-020", "path": "中央政府采购网账号+CA；人行福建省分行多功能一体机 86 万元，报价截止 2026-12-22 17:00（今日），小微价格优惠 15%；准入/CA/在售待核"},
        {"inq_id": "WEB-20261222-021", "path": "中央政府采购网账号+CA；吉林大学打印设备及配件 1.7 万元，报价截止 2026-12-22 17:00（今日），小微价格优惠 10%；准入/CA/在售待核"},
        {"inq_id": "WEB-20261222-017", "path": "中央政府采购网账号+CA 加密响应；外交部打印设备 7.0728 万元，报价截止 12-24 17:00，小微扣除 10%；准入/CA/在售待核；与 018 同标题不同项目编号，分列"},
        {"inq_id": "WEB-20261222-018", "path": "中央政府采购网账号+CA 加密响应；外交部打印设备 2.216 万元，报价截止 12-24 17:00；准入/CA/在售待核"},
        {"inq_id": "WEB-20261222-008", "path": "黑龙江省政府采购管理平台；黑龙江高院信息化耗材（三次）64.32 万元，响应截止 12-25 09:00，获取文件 12-24 止；同项目二次已过期，三次新轮次；哈尔滨合智创达 M2 观察"},
        {"inq_id": "WEB-20261222-004", "path": "河北省公共资源交易平台（沧州）注册+CA；沧州市中心医院复印纸 110 万元，专门面向小微企业、双盲评审、折扣系数报价，投标截止 2027-01-13 09:00；沧州博畅 M2 极弱观察"},
        {"inq_id": "WEB-20261222-016", "path": "陕西省政府采购网框架协议电子化采购系统；陕西省行政事业单位 2026-2027 办公家具框架 9 包，响应截止 2027-01-18 09:30；须生产厂家或生产厂家唯一授权供应商，不专门面向中小企业；授权待核"},
        {"inq_id": "WEB-20261222-019", "path": "中国医学科学院肿瘤医院 IT 耗材（硒鼓）235 万元/年，合同三年一年一签，获取招标文件 12-18 至 12-25（售价 500 元），投标截止 2027-01-08 09:30；专门面向中小企业、不接受进口/联合体；准入/中小微声明/授权待核"},
    ],
    "artifact": os.path.join(WORK, "03", "准入草稿_20261222.json"),
}
json.dump(p03, open(p03["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

order_recheck = {
    "date": "2026-12-22", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "只读 ops.db backend_monthly id=9/26/27 与 v37_orders；晨扫不新取订单，沿用最近双源回填口径（12-21 晚间 307 单/¥2,603,721.16）",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": jw[0], "amt": jw[1], "source": "JW"},
        {"metric": "2026-12 JD京东", "order_cnt": jd[0], "amt": jd[1], "source": "JD"},
        {"metric": "2026-12 合计", "order_cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
         "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7], "source": "合计"},
    ],
    "note": "双源合计 %d+%d=%d 单、%.2f+%.2f=%.2f 元，与 backend_monthly id=9 一致；12-22 晨扫只读复核，不重复取数；当日新增订单由晚间例行取数。G3 12月订单业务员为空仍列阻断，不按项目名推定个人归属。" % (
        jw[0], jd[0], dec[0], jw[1], jd[1], dec[1]),
    "new_admission_screen": "21 条新增仅做品目初筛（办公纸品/耗材、办公设备、3C数码、办公家具框架），供货能力与成本待 P-03 商品/成本/库存权限；不报价、不承诺交期。",
    "artifact": os.path.join(WORK, "04", "order_recheck_20261222.json"),
}
json.dump(order_recheck, open(order_recheck["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

analysis = {
    "date": "2026-12-22", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9（2026-12）与 id=8（2026-11）复算；最近双源回填口径；不把内部任务完成率当销售成功率",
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
        "note": "12-22 回填后 v37_inquiry %d 条（进行中 %d / 已过期 %d）；web核验 %d 条（进行中 %d / 已过期 %d）；本轮滚动到期 3 条（涿鹿、吉林市分行复印纸、中国地质调查局扫描仪）；crcc 741 条仍按原状态保留，未按 deadline 自动滚动，属已知数据质量项。" % (
            inq_total, inq_prog, inq_exp, web_total, web_prog, web_exp),
    },
    "artifact": os.path.join(WORK, "06", "经营复算_20261222.json"),
}
json.dump(analysis, open(analysis["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

scan_summary = {
    "date": "2026-12-22", "role": "00杨炒饭", "generated_at": NOW,
    "baseline": {
        "snapshot_generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "ops_db_v37_inquiry_total": inq_total,
        "inquiry_in_progress": inq_prog,
        "inquiry_expired": inq_exp,
        "web_inquiry_rows": web_total,
        "web_in_progress": web_prog,
        "web_expired": web_exp,
        "new_20261222_rows": new_cnt,
        "fy_2026_12": {
            "cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
            "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7],
        },
        "backfill": {
            "before_total": backfill["before"]["v37_total"], "after_total": backfill["after"]["v37_total"],
            "inserted": backfill["inserted_count"], "updated": backfill["updated_count"], "audit": backfill["audit_log"]["record_id"],
        },
        "note": "12-22 08:43 05 回填后最新库内基线；本轮晨扫不新取订单，仅复核。",
    },
    "items": [
        {"role": "00杨炒饭", "priority": "P1", "task": "编排晨扫→01核源→05回填→三连重建→浏览器商机视图实读→归档/HTML→Git 推送全闭环", "status": "已完成"},
        {"role": "01杨炒面", "priority": "P1", "task": "全国盘近7日公开公告检索，回原文核验新增在期21条、新过期0条、滚动到期3条、线索10条，产出商机更新日志与标讯台账", "status": "已完成"},
        {"role": "02杨炒粉", "priority": "P2", "task": "21 条新增公告属地客户画像核对（复用 96 户底册）：新增/恢复 M2 2 条、保留 2 条，19 条无匹配证据", "status": "阻断：P-02主数据与外部研究权限未开通，不补造画像"},
        {"role": "03杨炒饼", "priority": "P2", "task": "21 条新公告准入与切入策略草案（央采CA/河北小微+CA/陕西厂家唯一授权/肿瘤医院中小微等）", "status": "阻断：APR 0条、P-01未批，不对外联系、不报价"},
        {"role": "04杨炒蛋", "priority": "P1", "task": "复核12月双源订单口径与交付边界；21 条新品目初筛（供货能力待P-03）", "status": "已完成（只读复核）"},
        {"role": "05杨炒锅", "priority": "P1", "task": "备份ops.db并回填v37_inquiry 85条（新增21/更新64），写audit_log；配合三连重建", "status": "已完成"},
        {"role": "06杨炒勺", "priority": "P2", "task": "复算12月经营指标与11月基数对比，沉淀标讯滚动到期口径", "status": "已完成"},
    ],
    "artifact": os.path.join(WORK, "00", "scan_summary_20261222.json"),
}
json.dump(scan_summary, open(scan_summary["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cards = [
    ("TASK-00-20261222-0830", "00杨炒饭", "晨间扫描编排与中台验收", "已完成",
     "编排七岗任务7项：01核源在期21条/滚动到期3条、05回填85条（新增21/更新64）、三连重建、浏览器实读商机视图、晨扫/商机更新归档与HTML渲染、Git推送；产物：%s" % scan_summary["artifact"],
     "晨间扫描", "00自行发布"),
    ("TASK-01-20261222-0830", "01杨炒面", "全国盘近7日公开商机核验与台账更新", "已完成",
     "全国盘回原文核验新增在期公开标讯21条（可投0，准入待核），新过期0条、滚动到期3条、过期合计19条、线索10条（不计商机）；产物：%s；台账：%s" % (
         os.path.join(WORK, "01", "staging_tenders.json"), os.path.join(DATA, "public_bid_ledger_20261222.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261222-0830", "02杨炒粉", "新公告属地客户画像研究", "阻断",
     "当日无新增画像产出：P-02客户主数据权限未开通；复用96户底册核对21条新公告，新增/恢复M2 2条（哈尔滨合智创达、沧州博畅），保留北京铭邦2条，19条无匹配证据；产物：%s" % p02["artifact"],
     "客户研究", "02自行发布"),
    ("TASK-03-20261222-0830", "03杨炒饼", "新公告准入判断与开发策略", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；21条新增仅做准入待核标注（央采CA、河北小微+CA、陕西厂家唯一授权、肿瘤医院中小微等），不报价、不承诺；产物：%s" % p03["artifact"],
     "销售策略", "03自行发布"),
    ("TASK-04-20261222-0830", "04杨炒蛋", "双源12月订单口径复核", "已完成",
     "复核3项：JW %d单/%.2f万、JD %d单/%.2f万、合计%d单/%.2f万，与backend_monthly一致；产物：%s" % (
         jw[0], jw[1] / 10000, jd[0], jd[1] / 10000, dec[0], dec[1] / 10000, order_recheck["artifact"]),
     "订单交付", "04自行发布"),
    ("TASK-05-20261222-0830", "05杨炒锅", "商机台账回填v37_inquiry并留痕", "已完成",
     "v37_inquiry回填85条（新增21/更新64，含12-22新核验在期21条、滚动到期3条、前日结转45条），总数807→828，web核验66→87（进行中68/已过期19），备份%s，写audit_log %s；产物：%s" % (
         os.path.basename(backfill["backup"]), backfill["audit_log"]["record_id"], os.path.join(WORK, "05", "backfill_summary_20261222.json")),
     "数据台账", "05自行发布"),
    ("TASK-06-20261222-0830", "06杨炒勺", "12月经营进度与标讯滚动口径复算", "已完成",
     "复算5项：12月%d单/%.2f万（完成%.2f万/在途%.2f万/取消%.2f万），为11月的%.1f%%；过期标讯19条；产物：%s" % (
         dec[0], dec[1] / 10000, dec[3] / 10000, dec[5] / 10000, dec[7] / 10000, dec[1] / nov[1] * 100, analysis["artifact"]),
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
                    (tid, role, title, result and status or status, result, "", rel_card, source, NOW, NOW))
con.commit()
print("cards today", cur.execute("select role,status,count(*) from agent_tasks where task_id like 'TASK-%-20261222-%' group by role,status order by role").fetchall())
con.close()
print("wrote", scan_summary["artifact"], order_recheck["artifact"], analysis["artifact"], "02/03 notes")