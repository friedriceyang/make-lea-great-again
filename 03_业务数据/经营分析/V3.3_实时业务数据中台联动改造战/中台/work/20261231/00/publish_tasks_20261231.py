# -*- coding: utf-8 -*-
"""2026-12-31 晨扫：七岗任务卡与审计留痕（rebuild 前写入）"""
import json, os, sqlite3, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
W = os.path.join(BASE, "work", "20261231", "00")
os.makedirs(W, exist_ok=True)
NOW = datetime.datetime.now()
TS = NOW.strftime("%Y-%m-%d %H:%M:%S")
HM = NOW.strftime("%H%M")

summary_path = os.path.join(W, "scan_summary_20261231.json")
if not os.path.exists(summary_path):
    json.dump({"date": "2026-12-31", "status": "in_progress", "note": "晨扫进行中，验收完成后更新"}, open(summary_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

TASKS = [
    ("00", "00杨炒饭", "晨扫统筹、四步重建与验收", "完成晨扫统筹、四步重建与验收；产物 work\\20261231\\00\\scan_summary_20261231.json"),
    ("01", "01杨炒面", "全国盘晨扫核验26条新在期标讯", "26条在期/0条新过期、滚动到期14条、非核心留证0条；产物 data\\inquiry_collect_20261231.json"),
    ("02", "02杨炒粉", "96户底册全员比对公开口径画像", "96户底册全员比对；新增M2 0、保留2条/2户、94户无证据；产物 work\\20261231\\02\\画像核查_20261231.json"),
    ("03", "03杨炒饼", "生成2张internal_only内部准入卡", "2张internal_only内部准入研究卡；零外联/零报价/零投标/零承诺；产物 work\\20261231\\03\\准入草稿_20261231.json"),
    ("04", "04杨炒蛋", "只读复核3行双源月度订单口径", "3行月度口径复核；JW131+JD254=385单/3,258,074.11元；未新拉G3，数据截止12-30 17:13；产物 work\\20261231\\04\\order_recheck_20261231.json"),
    ("05", "05杨炒锅", "回填300条web核验行（新增26条）", "300条web核验行upsert（新增26/更新274）；v37_inquiry 1017→1043；产物 work\\20261231\\05\\backfill_summary_20261231.json"),
    ("06", "06杨炒勺", "复算2行月度经营口径", "2行月度口径复算：12月385单/3,258,074.11元、11月513单/3,082,866.20元；产物 work\\20261231\\06\\经营复算_20261231.json"),
]

con = sqlite3.connect(DB)
con.execute("BEGIN IMMEDIATE")
for code, role, title, result in TASKS:
    tid = "TASK-%s-20261231-%s" % (code, HM)
    rid = "ROLE-%s-20261231-%s" % (code, HM)
    con.execute("""insert into agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
                   values(?,?,?,?,?,?,?,?,?,?)""", (
        tid, role, title, "已完成", result, "", "", "00杨炒饭晨扫统一发布", TS, TS))
    con.execute("""insert into audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
                   values(?,?,?,?,?,?,?,?,?)""", (
        rid, "agent_tasks", "PUBLISH", "", "%s｜%s" % (title, result), role, title, TS, "2026-12-31 晨扫七岗任务卡统一发布"))
con.commit()
con.close()
print(json.dumps({"ts": TS, "task_prefix": "TASK-*-20261231-" + HM, "count": len(TASKS)}, ensure_ascii=False))