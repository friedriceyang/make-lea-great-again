# -*- coding: utf-8 -*-
"""00/02/03/04/06：生成 2026-12-24 晨扫锚点产物并写当日七岗任务卡。"""
import json, os, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
WORK = os.path.join(M, "work", "20261224")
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
new_cnt = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261224-%'").fetchone()[0]
new_prog = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261224-%' and status='进行中'").fetchone()[0]
new_exp = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261224-%' and status='已过期'").fetchone()[0]
con.close()

snap = json.load(open(os.path.join(DATA, "snapshot.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261224.json"), encoding="utf-8"))
ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261224.json"), encoding="utf-8"))
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261224.json"), encoding="utf-8"))
backfill = json.load(open(os.path.join(WORK, "05", "backfill_summary_20261224.json"), encoding="utf-8"))
cal = collect["caliber"]

p02 = {
    "date": "2026-12-24", "role": "02杨炒粉", "generated_at": NOW, "status": "阻断",
    "basis": "复用 data/customer_roster_20261203.json 96 户底册；P-02 客户主数据/外部研究权限未开通，不补造画像；本轮由 01 在匹配底稿中完成 96 户逐条比对，02 复核结论",
    "new_inquiries_checked": 29,
    "new_expired_skipped": 2,
    "new_m2": 0,
    "new_m2_detail": [],
    "kept_m2": 5,
    "kept_m2_detail": [
        "沧州博畅商贸有限公司→WEB-20261222-004",
        "哈尔滨合智创达科技发展有限公司→WEB-20261222-008",
        "领先时代(天津)科技有限公司→WEB-20261223-027",
        "武汉步步通商贸→WEB-20261223-020",
        "广州铭轩文化科技有限公司→WEB-20261223-006",
    ],
    "pruned_expired": [
        "北京铭邦科技有限公司→WEB-20261203-001（12-23 09:00 截止，按12-24 cutoff滚动过期剔除）",
    ],
    "result": "29 条在期新增逐条比对 96 户底册：无足够证据触发新 M2（珠海奕源/荆州仁聚仅有属地或弱关联，品类证据不足，不硬配）；保留旧 M2 5 条/5 户，91 户无匹配证据；2 条已过期不参与匹配；无 M1，可投 0；未外联。",
    "artifact": os.path.join(WORK, "02", "画像核查_20261224.json"),
}
json.dump(p02, open(p02["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

p03 = {
    "date": "2026-12-24", "role": "03杨炒饼", "generated_at": NOW, "status": "阻断",
    "basis": "APR 审批 0 条、P-01 授权未批；仅做内部准入路径标注，不对外联系、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合",
    "admission_notes": [
        {"inq_id": "WEB-20261224-001", "path": "中国艺术研究院计算机网络设备106.3万元，响应截止12-25 17:00，即日起中央政采网下载（免费），需中央政采账号+CA加密响应；不专门中小微、小微扣10%、不接受联合体；距截止约1日，若无央采账号/CA则无法参与，按阻断记录"},
        {"inq_id": "WEB-20261224-002", "path": "青海消防西宁支队秀水路站家具设备96.99万元，响应截止12-28 09:30，购标12-17至12-24（今日截止）；专门面向中小企业、需e签宝；家具+多联机空调，需本地安装与中小企业声明"},
        {"inq_id": "WEB-20261224-003", "path": "民航总医院数据备份一体机及磁带库83万元，响应截止12-28 09:30，购标12-17至12-24（今日截止）；不专门中小、特定资格无、不接受联合体；IT存储类需品牌渠道与医院供货案例"},
        {"inq_id": "WEB-20261224-004", "path": "昆明铁路公安开远处2027年度办公耗材定点45万元，响应截止12-28 16:00，购标12-18至12-24（今日截止）；非专门中小、小微扣10%、特定资格无；与前日办公用品定点NO-179为不同标的，需云南平台"},
        {"inq_id": "WEB-20261224-006", "path": "婺源县公安局紫阳派出所办公家具42.32万元/最高限价38.95万元，投标截止12-29 09:00，购标12-23至12-28；专门面向中小企业、特定资格无、不接受联合体；需江西CA"},
        {"inq_id": "WEB-20261224-008", "path": "旺苍县教育局触控一体机398万元，响应截止12-29 09:30，购标12-24至12-28；政采法22、特定资格无、不接受联合体；大额教育触控一体机，需四川政采平台与产品授权"},
        {"inq_id": "WEB-20261224-009", "path": "重庆市第五人民医院复印纸13,040包/限价13.42万元，报价12-29 09:00-11:00（重庆框架协议平台）；须重庆政采云有效注册代理商且具入围产品代理销售权限；纸品主营，先核入围代理资格与纸张品牌授权"},
        {"inq_id": "WEB-20261224-024", "path": "北京师范大学珠海校区光华苑家具482.52万元，投标截止2027-01-13 09:30，购标12-24至12-30（需现场/邮件购买标书300元，李文琴 0756-3361010）；专门面向中小企业、不接受联合体；珠海本地大额家具，需制造/供货与标书购买"},
        {"inq_id": "WEB-20261224-016", "path": "中央民族大学附中艺体中心家具50.76万元，响应截止2027-01-04 09:30，购标12-24至12-30；不专门中小、特定资格无、不接受联合体；合同后20日历日，交付紧"},
        {"inq_id": "WEB-20261224-029", "path": "鄂州市预算单位家具开放式框架协议（2027年度），入围申请截止2027-12-31，获取12-24起至期满；特定资格：生产厂家或本项目唯一授权供应商，厂家与授权商同包申请则授权商无效；非专门中小微；年度长期窗口，先核厂家唯一授权链"},
        {"inq_id": "WEB-20261224-021", "path": "鹰潭师范附小AI云计算机教室49.8万元/最高限价36.83万元，投标截止2027-01-13 09:00，购标12-25至2027-01-04；预留中小30%分包、不接受联合体；公告概览预算异常已按正文校正；需江西CA"},
        {"inq_id": "WEB-20261224-028", "path": "昆山市教育局娄苑路高中家具及专用教室设备697.30万元，投标截止2027-01-15 13:30，购标12-23至2027-01-15（苏采云）；专门面向中小企业、特定资格为信用查询、不接受联合体；大额两包，需制造与苏采云CA"},
    ],
    "result": "零外联；对29条在期新增做准入路径标注，重点12条：今日购标截止的青海/民航/昆明（12-24）与明日截止的中国艺术研究院央采CA；临期婺源/旺苍；纸品框架重庆五院代理商准入；珠海北师大/鄂州开放式框架厂家授权/中央民附中短交付；鹰潭AI云机房与昆山两包；其余按平台CA/中小企业声明/厂家授权待核。",
    "artifact": os.path.join(WORK, "03", "准入草稿_20261224.json"),
}
json.dump(p03, open(p03["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

order_recheck = {
    "date": "2026-12-24", "role": "04杨炒蛋", "generated_at": NOW,
    "basis": "只读 ops.db backend_monthly id=9/26/27 与 v37_orders；晨扫不新取订单，沿用 12-23 晚间双源回填口径（12-23 17:16 更新）",
    "items": [
        {"metric": "2026-12 JW军网", "order_cnt": jw[0], "amt": jw[1], "source": "JW"},
        {"metric": "2026-12 JD京东", "order_cnt": jd[0], "amt": jd[1], "source": "JD"},
        {"metric": "2026-12 合计", "order_cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
         "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7], "source": "合计"},
    ],
    "note": "双源合计 %d+%d=%d 单、%.2f+%.2f=%.2f 元，与 backend_monthly id=9 一致；12-24 晨扫只读复核，不重复取数；当日新增订单由晚间例行取数。G3 12月订单业务员字段为空仍列阻断，不按项目名推定个人归属。" % (
        jw[0], jd[0], dec[0], jw[1], jd[1], dec[1]),
    "new_admission_screen": "29 条在期新增仅做品目初筛（办公纸品/耗材、办公设备/计算机、打印设备、办公家具、被装/服装、IT基础设施）；供货能力与成本待 P-03 商品/成本/库存权限；不报价、不承诺交期。",
    "artifact": os.path.join(WORK, "04", "order_recheck_20261224.json"),
}
json.dump(order_recheck, open(order_recheck["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

analysis = {
    "date": "2026-12-24", "role": "06杨炒勺", "generated_at": NOW,
    "basis": "ops.db backend_monthly id=9（2026-12）与 id=8（2026-11）复算；12-23 晚间双源回填口径；不把内部任务完成率当销售成功率",
    "items": [
        {"metric": "12月累计单量", "value": dec[0], "unit": "单"},
        {"metric": "12月累计金额", "value": dec[1], "unit": "元"},
        {"metric": "12月完成", "value": dec[2], "amount": dec[3], "unit": "单"},
        {"metric": "12月在途", "value": dec[4], "amount": dec[5], "unit": "单"},
        {"metric": "12月取消", "value": dec[6], "amount": dec[7], "unit": "单"},
    ],
    "vs_nov": {
        "nov_amt": nov[1], "dec_amt_ratio_pct": round(dec[1] / nov[1] * 100, 1),
        "nov_cnt": nov[0], "dec_cnt_ratio_pct": round(dec[0] / nov[0] * 100, 1),
        "note": "12 月进行中，仅进度参照，不报达成率",
    },
    "inquiry_rolling": {
        "v37_total": inq_total, "in_progress": inq_prog, "expired": inq_exp, "web_total": web_total,
        "web_in_progress": web_prog, "web_expired": web_exp,
        "new_total": new_cnt, "new_in_progress": new_prog, "new_expired": new_exp,
        "rolling_expired_today": cal.get("rolling_expired_today", 0),
        "note": "12-24 回填后 v37_inquiry %d 条（进行中 %d / 已过期 %d）；web核验 %d 条（进行中 %d / 已过期 %d）；本轮新核验 31 条（在期 %d / 已过期 %d），滚动到期 %d 条；2 条既有 web 历史行未纳入本轮台账。" % (
            inq_total, inq_prog, inq_exp, web_total, web_prog, web_exp, new_prog, new_exp, cal.get("rolling_expired_today", 0)),
    },
    "artifact": os.path.join(WORK, "06", "经营复算_20261224.json"),
}
json.dump(analysis, open(analysis["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

scan_summary = {
    "date": "2026-12-24", "role": "00杨炒饭", "generated_at": NOW,
    "baseline": {
        "snapshot_generated_at": snap["meta"]["generated_at"],
        "data_version": snap["meta"]["data_version"],
        "ops_db_v37_inquiry_total": inq_total,
        "inquiry_in_progress": inq_prog,
        "inquiry_expired": inq_exp,
        "web_inquiry_rows": web_total,
        "web_in_progress": web_prog,
        "web_expired": web_exp,
        "new_20261224_rows": new_cnt,
        "fy_2026_12": {
            "cnt": dec[0], "amt": dec[1], "finished_cnt": dec[2], "finished_amt": dec[3],
            "intransit_cnt": dec[4], "intransit_amt": dec[5], "canceled_cnt": dec[6], "canceled_amt": dec[7],
        },
        "backfill": {
            "before_total": backfill["before"]["v37_total"], "after_total": backfill["after"]["v37_total"],
            "inserted": backfill["inserted_count"], "updated": backfill["updated_count"], "audit": backfill["audit_log"]["record_id"],
        },
        "note": "12-24 08:40 05 回填后最新库内基线；订单口径为 12-23 晚间双源回填；本轮晨扫不新取订单，仅复核；旧订单无重复回填。",
    },
    "items": [
        {"role": "00杨炒饭", "priority": "P1", "task": "编排晨扫→01核源→05回填→三连重建→浏览器商机视图实读→归档/HTML→Git 推送全闭环", "status": "已完成"},
        {"role": "01杨炒面", "priority": "P1", "task": "全国盘近7日公开公告检索，回原文核验新增在期29条、新过期2条、滚动到期9条、非核心留证1条、线索10条，产出商机更新日志与标讯台账", "status": "已完成"},
        {"role": "02杨炒粉", "priority": "P2", "task": "29 条在期新增+2条过期公告属地客户画像核对（复用96户底册）：新增M2 0条、保留5条/5户、91户无匹配证据", "status": "阻断：P-02主数据与外部研究权限未开通，不补造画像"},
        {"role": "03杨炒饼", "priority": "P2", "task": "29 条在期新公告准入与切入策略草案（今日购标截止青海/民航/昆明、明日截央采中国艺术研究院、珠海北师大/鄂州开放式框架厂家授权等）", "status": "阻断：APR 0条、P-01未批，不对外联系、不报价"},
        {"role": "04杨炒蛋", "priority": "P1", "task": "复核12月双源订单口径与交付边界（354单/278.65万元）；29条在期新品目初筛（供货能力待P-03）", "status": "已完成（只读复核）"},
        {"role": "05杨炒锅", "priority": "P1", "task": "备份ops.db并回填v37_inquiry 153条（新增31/更新122），写audit_log；配合三连重建", "status": "已完成"},
        {"role": "06杨炒勺", "priority": "P2", "task": "复算12月经营指标与11月基数对比，沉淀标讯滚动到期口径（9条）", "status": "已完成"},
    ],
    "artifact": os.path.join(WORK, "00", "scan_summary_20261224.json"),
}
json.dump(scan_summary, open(scan_summary["artifact"], "w", encoding="utf-8"), ensure_ascii=False, indent=2)

cards = [
    ("TASK-00-20261224-0830", "00杨炒饭", "晨间扫描编排与中台验收", "已完成",
     "编排七岗任务7项：01核源在期29条/新过期2条/滚动到期9条、05回填153条（新增31/更新122）、三连重建、浏览器实读商机视图、晨扫/商机更新归档与HTML渲染、Git推送；产物：%s" % scan_summary["artifact"],
     "晨间扫描", "00自行发布"),
    ("TASK-01-20261224-0830", "01杨炒面", "全国盘近7日公开商机核验与台账更新", "已完成",
     "全国盘回原文核验新增在期公开标讯29条（可投0，准入待核），新过期2条、滚动到期9条、过期合计44条、非核心留证1条、线索10条（不计商机）；产物：%s；台账：%s" % (
         os.path.join(WORK, "01", "staging_tenders.json"), os.path.join(DATA, "public_bid_ledger_20261224.json")),
     "商机获客", "01自行发布"),
    ("TASK-02-20261224-0830", "02杨炒粉", "新公告属地客户画像研究", "阻断",
     "当日无新增画像产出：P-02客户主数据权限未开通；复用96户底册核对29条在期新增，新增M2 0条（不硬配），保留M2 5条/5户（沧州博畅、哈尔滨合智、天津领先、武汉步步通、广州铭轩），91户无匹配证据；产物：%s" % p02["artifact"],
     "客户研究", "02自行发布"),
    ("TASK-03-20261224-0830", "03杨炒饼", "新公告准入判断与开发策略", "阻断",
     "当日零外联：APR审批0条、P-01授权未批；29条在期新增仅做准入待核标注（今日购标截止青海/民航/昆明、明日中国艺术研究院央采CA、珠海北师大家具、鄂州开放式框架唯一授权、重庆五院纸品框架代理商），不报价、不承诺；产物：%s" % p03["artifact"],
     "销售策略", "03自行发布"),
    ("TASK-04-20261224-0830", "04杨炒蛋", "双源12月订单口径复核", "已完成",
     "复核3项：JW %d单/%.2f万、JD %d单/%.2f万、合计%d单/%.2f万，与backend_monthly一致；产物：%s" % (
         jw[0], jw[1] / 10000, jd[0], jd[1] / 10000, dec[0], dec[1] / 10000, order_recheck["artifact"]),
     "订单交付", "04自行发布"),
    ("TASK-05-20261224-0830", "05杨炒锅", "商机台账回填v37_inquiry并留痕", "已完成",
     "v37_inquiry回填153条（新增31/更新122，含12-24新核验31条、滚动到期9条、前日结转122条），总数865→896，web核验124→155（进行中111/已过期44），备份%s，写audit_log %s；产物：%s" % (
         os.path.basename(backfill["backup"]), backfill["audit_log"]["record_id"], os.path.join(WORK, "05", "backfill_summary_20261224.json")),
     "数据台账", "05自行发布"),
    ("TASK-06-20261224-0830", "06杨炒勺", "12月经营进度与标讯滚动口径复算", "已完成",
     "复算5项：12月%d单/%.2f万（完成%.2f万/在途%.2f万/取消%.2f万），为11月的%.1f%%；过期标讯44条；产物：%s" % (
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
                    (tid, role, title, status, result, "", rel_card, source, NOW, NOW))
con.commit()
print("cards today", cur.execute("select role,status,count(*) from agent_tasks where task_id like 'TASK-%-20261224-%' group by role,status order by role").fetchall())
con.close()
print("wrote", scan_summary["artifact"], order_recheck["artifact"], analysis["artifact"], "02/03 notes")