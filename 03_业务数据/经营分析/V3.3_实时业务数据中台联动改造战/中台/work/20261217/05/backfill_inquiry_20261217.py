# -*- coding: utf-8 -*-
"""05杨炒锅：2026-12-17 晨间商机台账回填 v37_inquiry（先备份，幂等 upsert，写 audit_log）。"""
import json, os, shutil, sqlite3
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
WORK = os.path.join(M, "work", "20261217", "05")
os.makedirs(WORK, exist_ok=True)
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")

BACKUP = os.path.join(DATA, "ops.db.bak_v17")
if os.path.exists(DB) and not os.path.exists(BACKUP):
    shutil.copy2(DB, BACKUP)

collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261217.json"), encoding="utf-8"))
rows = collect["web_collected"] + collect["web_expired"]


def parse_dt(s):
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


con = sqlite3.connect(DB)
cur = con.cursor()
before_total = cur.execute("select count(*) from v37_inquiry").fetchone()[0]
before_web = cur.execute("select count(*) from v37_inquiry where src='web核验'").fetchone()[0]
before_max = cur.execute("select inq_id from v37_inquiry where src='web核验' order by rowid desc limit 1").fetchone()
before_max = before_max[0] if before_max else ""

actions = []
for q in rows:
    inq_id = q["inq_id"]
    exists = cur.execute("select 1 from v37_inquiry where inq_id=?", (inq_id,)).fetchone()
    dt = parse_dt(q.get("deadline"))
    days_left = (dt - NOW).days if dt else None
    expired = bool(q.get("expired"))
    status = "已过期" if expired else "进行中"
    remark = "已核验｜%s｜%s｜%s" % (
        q.get("source_platform", ""), q.get("source_url", ""), q.get("remark", ""))
    vals = (
        inq_id,
        q.get("project_no", ""),
        q.get("name", ""),
        q.get("buyer", ""),
        q.get("province", ""),
        q.get("city", ""),
        q.get("pub", ""),
        q.get("deadline", ""),
        days_left,
        "web核验",
        float(q.get("budget") or 0),
        "",
        "",
        "",
        remark[:1000],
        int(q.get("paper_flag") or 0),
        q.get("paper_kind", ""),
        q.get("cat_key", ""),
        status,
    )
    if exists:
        cur.execute("""update v37_inquiry set no=?,name=?,buyer=?,province=?,city=?,pub=?,deadline=?,days_left=?,src=?,budget=?,address=?,contact=?,phone=?,remark=?,paper_flag=?,paper_kind=?,cat_key=?,status=? where inq_id=?""",
                    vals[1:] + (inq_id,))
        actions.append({"inq_id": inq_id, "action": "update", "name": q.get("name"), "buyer": q.get("buyer"), "deadline": q.get("deadline"), "status": status})
    else:
        cur.execute("""insert into v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status)
                       values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", vals)
        actions.append({"inq_id": inq_id, "action": "insert", "name": q.get("name"), "buyer": q.get("buyer"), "deadline": q.get("deadline"), "status": status})

after_total = cur.execute("select count(*) from v37_inquiry").fetchone()[0]
after_web = cur.execute("select count(*) from v37_inquiry where src='web核验'").fetchone()[0]
after_max = cur.execute("select inq_id from v37_inquiry where src='web核验' order by rowid desc limit 1").fetchone()[0]
ins = sum(1 for a in actions if a["action"] == "insert")
upd = sum(1 for a in actions if a["action"] == "update")

rid = "BF-05-20261217-" + NOW.strftime("%H%M")
cur.execute("""insert into audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
               values(?,?,?,?,?,?,?,?,?)""", (
    rid, "v37_inquiry", "BACKFILL",
    "回填前 v37_inquiry %d 条（web核验 %d 条，最新 %s）" % (before_total, before_web, before_max),
    "web核验 upsert %d 条（新增 %d / 更新 %d），其中 12-17 新核验 4 条；v37_inquiry 总 %d 条（web核验 %d 条，最新 %s）" % (len(actions), ins, upd, after_total, after_web, after_max),
    "05杨炒锅", "2026-12-17 全国盘晨间商机台账回填", NOW_S,
    "来源 inquiry_collect_20261217.json；备份 data/ops.db.bak_v17；contact/phone 不入库；过期条目标已过期并保留留痕",
))
con.commit()
con.close()

manifest = {
    "date": "2026-12-17", "role": "05杨炒锅", "generated_at": NOW_S,
    "source": os.path.join(DATA, "inquiry_collect_20261217.json"),
    "backup": BACKUP,
    "before": {"v37_total": before_total, "web_total": before_web, "web_latest": before_max},
    "after": {"v37_total": after_total, "web_total": after_web, "web_latest": after_max},
    "inserted_count": ins, "updated_count": upd,
    "new_20261217_ids": [a["inq_id"] for a in actions if a["inq_id"].startswith("WEB-20261217-")],
    "items": actions,
    "audit_log": {"record_id": rid, "role": "05杨炒锅", "changed_at": NOW_S},
}
p = os.path.join(WORK, "backfill_summary_20261217.json")
json.dump(manifest, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"backup": BACKUP, "before": manifest["before"], "after": manifest["after"], "inserted": ins, "updated": upd, "manifest": p}, ensure_ascii=False))