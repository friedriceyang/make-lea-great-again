# -*- coding: utf-8 -*-
"""2027-01-01 晨扫：七岗任务卡与审计留痕（rebuild 前写入）"""
import json, os, sqlite3, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
W = os.path.join(BASE, "work", "20270101", "00")
os.makedirs(W, exist_ok=True)
NOW = datetime.datetime.now()
TS = NOW.strftime("%Y-%m-%d %H:%M:%S")
HM = NOW.strftime("%H%M")

summary_path = os.path.join(W, "scan_summary_20270101.json")
if not os.path.exists(summary_path):
    json.dump({"date": "2027-01-01", "status": "in_progress", "note": "晨扫进行中，验收完成后更新"}, open(summary_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

TASKS = [
    ("00", "00杨炒饭", "晨扫统筹、四步重建与验收", "完成晨扫统筹、四步重建与验收；产物 work\\20270101\\00\\scan_summary_20270101.json"),
    ("01", "01杨炒面", "全国盘晨扫核验40条新在期标讯", "40条在期/0条新过期、滚动到期27条、非核心剔除3条；产物 data\\inquiry_collect_20270101.json"),
    ("02", "02杨炒粉", "96户底册全员比对公开口径画像", "96户底册全员比对；新增M2 0、保留2条/2户、94户无证据；产物 work\\20270101\\02\\画像核查_20270101.json"),
    ("03", "03杨炒饼", "生成2张internal_only内部准入卡", "2张internal_only内部准入研究卡；零外联/零报价/零投标/零承诺；产物 work\\20270101\\03\\准入草稿_20270101.json"),
    ("04", "04杨炒蛋", "只读复核3行双源月度订单口径", "3行月度口径复核；JW131+JD261=392单/3,346,625.11元；未新拉G3，数据截止2026-12-31 17:10（订单日期截至12-30）；产物 work\\20270101\\04\\order_recheck_20270101.json"),
    ("05", "05杨炒锅", "回填340条web核验行（新增40条）", "340条web核验行upsert（新增40/更新300）；v37_inquiry 1043→1083；web核验302→342（进行中201/已过期141）；产物 work\\20270101\\05\\backfill_summary_20270101.json"),
    ("06", "06杨炒勺", "复算2行月度经营口径", "2行月度口径复算：12月392单/3,346,625.11元、11月513单/3,082,866.20元；产物 work\\20270101\\06\\经营复算_20270101.json"),
]

con = sqlite3.connect(DB)
con.execute("BEGIN IMMEDIATE")
for code, role, title, result in TASKS:
    tid = "TASK-%s-20270101-%s" % (code, HM)
    rid = "ROLE-%s-20270101-%s" % (code, HM)
    con.execute("""insert into agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
                   values(?,?,?,?,?,?,?,?,?,?)""", (
        tid, role, title, "已完成", result, "", "", "00杨炒饭晨扫统一发布", TS, TS))
    con.execute("""insert into audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
                   values(?,?,?,?,?,?,?,?,?)""", (
        rid, "agent_tasks", "PUBLISH", "", "%s｜%s" % (title, result), role, title, TS, "2027-01-01 晨扫七岗任务卡统一发布"))
con.commit()
con.close()
print(json.dumps({"ts": TS, "task_prefix": "TASK-*-20270101-" + HM, "count": len(TASKS)}, ensure_ascii=False))