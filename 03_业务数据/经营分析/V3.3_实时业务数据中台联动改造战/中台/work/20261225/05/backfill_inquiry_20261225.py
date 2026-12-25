# -*- coding: utf-8 -*-
"""05杨炒锅：2026-12-25 晨间商机台账回填 v37_inquiry（备份→单事务→实测→audit_log）。"""
import json, os, shutil, sqlite3, hashlib
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
DB = os.path.join(DATA, "ops.db")
WORK = os.path.join(M, "work", "20261225", "05")
BACKUP_DIR = os.path.join(DATA, "backups")
os.makedirs(WORK, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
BACKUP = os.path.join(BACKUP_DIR, "ops.db.bak_" + NOW.strftime("%Y%m%d_%H%M%S"))
if not os.path.exists(BACKUP):
    shutil.copy2(DB, BACKUP)
raw = open(BACKUP, "rb").read()
bak_sha = hashlib.sha256(raw).hexdigest()
bak_size = len(raw)

COLLECT_P = os.path.join(DATA, "inquiry_collect_20261225.json")
collect = json.load(open(COLLECT_P, encoding="utf-8"))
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
con.execute("BEGIN IMMEDIATE")
cur = con.cursor()
before_total = cur.execute("select count(*) from v37_inquiry").fetchone()[0]
before_web = cur.execute("select count(*) from v37_inquiry where src='web核验'").fetchone()[0]
before_web_prog = cur.execute("select count(*) from v37_inquiry where src='web核验' and status='进行中'").fetchone()[0]
before_expired = cur.execute("select count(*) from v37_inquiry where status='已过期'").fetchone()[0]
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
        remark[:1800],
        int(q.get("paper_flag") or 0),
        q.get("paper_kind", ""),
        q.get("cat_key", ""),
        status,
    )
    if exists:
        cur.execute("""update v37_inquiry set no=?,name=?,buyer=?,province=?,city=?,pub=?,deadline=?,days_left=?,src=?,budget=?,address=?,contact=?,phone=?,remark=?,paper_flag=?,paper_kind=?,cat_key=?,status=? where inq_id=?""",
                    vals[1:] + (inq_id,))
        actions.append({"inq_id": inq_id, "action": "update", "name": q.get("name"), "buyer": q.get("buyer"),
                        "deadline": q.get("deadline"), "status": status})
    else:
        cur.execute("""insert into v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status)
                       values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", vals)
        actions.append({"inq_id": inq_id, "action": "insert", "name": q.get("name"), "buyer": q.get("buyer"),
                        "deadline": q.get("deadline"), "status": status})

after_total = cur.execute("select count(*) from v37_inquiry").fetchone()[0]
after_web = cur.execute("select count(*) from v37_inquiry where src='web核验'").fetchone()[0]
after_web_prog = cur.execute("select count(*) from v37_inquiry where src='web核验' and status='进行中'").fetchone()[0]
after_expired = cur.execute("select count(*) from v37_inquiry where status='已过期'").fetchone()[0]
after_max = cur.execute("select inq_id from v37_inquiry where src='web核验' order by rowid desc limit 1").fetchone()[0]
new_cnt = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261225-%'").fetchone()[0]
new_prog_cnt = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261225-%' and status='进行中'").fetchone()[0]
new_exp_cnt = cur.execute("select count(*) from v37_inquiry where inq_id like 'WEB-20261225-%' and status='已过期'").fetchone()[0]
rolling_ids = collect.get("rolling_expired_ids", [])
qmarks = ",".join("?" for _ in rolling_ids)
rolling_exp_cnt = cur.execute(f"select count(*) from v37_inquiry where inq_id in ({qmarks}) and status='已过期'", rolling_ids).fetchone()[0] if rolling_ids else 0
ins = sum(1 for a in actions if a["action"] == "insert")
upd = sum(1 for a in actions if a["action"] == "update")

rid = "BF-05-20261225-" + NOW.strftime("%H%M")
cur.execute("""insert into audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
               values(?,?,?,?,?,?,?,?,?)""", (
    rid, "v37_inquiry", "BACKFILL",
    "回填前 v37_inquiry %d 条（web核验 %d 条，其中进行中 %d；已过期 %d 条；最新 %s）" % (before_total, before_web, before_web_prog, before_expired, before_max),
    "web核验 upsert %d 条（新增 %d / 更新 %d），其中 12-25 新核验 21 条（在期21/已过期0）、滚动到期 17 条；v37_inquiry 总 %d 条（web核验 %d 条，其中进行中 %d；已过期 %d 条；最新 %s）" % (
        len(actions), ins, upd, after_total, after_web, after_web_prog, after_expired, after_max),
    "05杨炒锅", "2026-12-25 全国盘晨间商机台账回填", NOW_S,
    "来源 inquiry_collect_20261225.json；备份 %s；contact/phone 字段不入库；在期/过期状态随台账更新" % os.path.relpath(BACKUP, M),
))
con.commit()
con.close()

manifest = {
    "date": "2026-12-25", "role": "05杨炒锅", "generated_at": NOW_S,
    "source": COLLECT_P,
    "backup": BACKUP,
    "backup_bytes": bak_size,
    "backup_sha256": bak_sha,
    "before": {"v37_total": before_total, "web_total": before_web, "web_in_progress": before_web_prog, "expired_total": before_expired, "web_latest": before_max},
    "after": {"v37_total": after_total, "web_total": after_web, "web_in_progress": after_web_prog, "expired_total": after_expired, "web_latest": after_max},
    "inserted_count": ins, "updated_count": upd,
    "new_20261225_ids": [a["inq_id"] for a in actions if a["inq_id"].startswith("WEB-20261225-")],
    "new_20261225_in_db": new_cnt, "new_20261225_in_progress": new_prog_cnt, "new_20261225_expired": new_exp_cnt,
    "rolling_expired_confirmed": rolling_exp_cnt,
    "items": actions,
    "audit_log": {"record_id": rid, "role": "05杨炒锅", "changed_at": NOW_S},
}
p = os.path.join(WORK, "backfill_summary_20261225.json")
json.dump(manifest, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

collect["meta"]["db_write"] = {
    "mode": "done_after_05_backfill",
    "note": "05杨炒锅 %s 已先备份后单事务回填 v37_inquiry %d 条（新增 %d / 更新 %d），总数 %d→%d，web核验 %d→%d（进行中 %d / 已过期 %d）；审计记录 %s。" % (
        NOW_S, len(actions), ins, upd, before_total, after_total, before_web, after_web, after_web_prog, after_expired, rid),
    "backfill_summary": "work/20261225/05/backfill_summary_20261225.json"
}
json.dump(collect, open(COLLECT_P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

mp = os.path.join(DATA, "cust_inq_match_20261225.json")
m = json.load(open(mp, encoding="utf-8"))
cal = m["caliber"]
cal["inquiry_total"] = after_total
cal["inquiry_total_note"] = "%s 回填后 v37_inquiry 实读 %d 条（crcc %d + web核验 %d；web 进行中 %d / 已过期 %d）。" % (
    NOW_S, after_total, after_total - after_web, after_web, after_web_prog, after_expired)
cal["db_web_rows"] = after_web
cal["db_web_rows_note"] = "库内 web 核验行 %d 条（进行中 %d / 已过期 %d）；含 2 条既有在期历史行（WEB-20261214-004/005），已在 01 台账与晨扫报告单列。" % (after_web, after_web_prog, after_expired)
json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({"backup": BACKUP, "backup_bytes": bak_size, "sha256": bak_sha, "before": manifest["before"],
                  "after": manifest["after"], "inserted": ins, "updated": upd, "audit": rid, "manifest": p,
                  "new_20261225_in_db": new_cnt, "new_prog": new_prog_cnt, "new_exp": new_exp_cnt,
                  "rolling_expired_confirmed": rolling_exp_cnt}, ensure_ascii=False, indent=1))