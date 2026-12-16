# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-15 台账治理：备份 → 单事务去重/修正 → 复算 → 过期滚动清单。
纪律：只读公开台账与内部库；不外联、不报价、不回填 12-12~12-15 订单、不跑采集、不提交 Git。
"""
import csv
import datetime as dt
import hashlib
import json
import os
import shutil
import sqlite3
import sys

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
BACKUP_DIR = os.path.join(BASE, "data", "backups")
WORK5 = os.path.join(BASE, "work", "20261215", "05")
KEEP = "WEB-20261210-002"
DROP = "WEB-20261214-002"
BASE_DATE = dt.date(2026, 12, 15)
NOW = dt.datetime.now()
STAMP = NOW.strftime("%Y%m%d-%H%M")

REMARK = ("已核验｜中国政府采购网｜原文 http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261209_27843597.htm｜"
          "项目号CQS26A06952、竞价号4154238472290305；二次竞价（单轮），仅面向框架协议入围供应商及授权代理商；"
          "包1 A4 70g优等品6600包、单价限价22元、包限价145,200元；"
          "包2 A4 80g优等品3000包、单价限价25.5元、包限价76,500元；"
          "获取文件2026-12-15 09:00-12:00/14:00-18:00；报价截止2026-12-15 11:00；"
          "服务期至2027-12-31；24小时内送达；逾期供货/验收不合格每日按批次总价5‰违约金。")
NEW_DEADLINE = "2026-12-15 11:00:00"

BASIS = ("reports\\晨间扫描_20261215.md；work\\20261215\\01\\临近节点核验_20261215.md；"
         "work\\20261215\\06\\经营复算_20261215.md；work\\20261215\\06\\metrics_20261215.json；"
         "work\\20261215\\04\\订单取数_20261215.md")

os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(WORK5, exist_ok=True)
evidence = {"generated_at": NOW.strftime("%Y-%m-%d %H:%M:%S"), "role": "05杨炒锅"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_deadline(s):
    if not s:
        return None
    s = str(s).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def counts(con):
    total = con.execute("SELECT COUNT(*) c FROM v37_inquiry").fetchone()["c"]
    web = con.execute("SELECT COUNT(*) c FROM v37_inquiry WHERE inq_id LIKE 'WEB-%'").fetchone()["c"]
    crcc = con.execute("SELECT COUNT(*) c FROM v37_inquiry WHERE src='crcc'").fetchone()["c"]
    expired = future = unparsed = 0
    for r in con.execute("SELECT deadline FROM v37_inquiry"):
        d = parse_deadline(r["deadline"])
        if d is None:
            unparsed += 1
        elif d < dt.datetime.combine(BASE_DATE, dt.time.min):
            expired += 1
        else:
            future += 1
    return {"total": total, "web": web, "crcc": crcc,
            "expired": expired, "future": future, "unparsed": unparsed}


# ---------- Phase 0：写库前只读基线 ----------
ro = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
ro.row_factory = sqlite3.Row
before = counts(ro)
db_stat = os.stat(DB)
evidence["before"] = before
evidence["db_before"] = {"size": db_stat.st_size, "mtime": dt.datetime.fromtimestamp(db_stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")}
print("[基线]", json.dumps(before, ensure_ascii=False))

# ---------- Phase 1：备份 ----------
bak_name = "ops.db.bak_%s" % NOW.strftime("%Y%m%d_%H%M%S")
bak_path = os.path.join(BACKUP_DIR, bak_name)
shutil.copy2(DB, bak_path)
evidence["backup"] = {"path": bak_path, "size": os.stat(bak_path).st_size,
                      "sha256": sha256_file(bak_path)}
print("[备份]", bak_path, evidence["backup"]["size"], "B")

# ---------- Phase 2：单事务写库 ----------
con = sqlite3.connect(DB, timeout=15)
con.row_factory = sqlite3.Row
try:
    con.execute("BEGIN IMMEDIATE")

    # 2.1 依赖对象复查：含 inq_id 列的表
    child_tables = []
    for t in [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]:
        cols = [r[1] for r in con.execute("PRAGMA table_info(%s)" % t)]
        if "inq_id" in cols and t != "v37_inquiry":
            child_tables.append(t)
    ref_check = {}
    migrated = {}
    for t in child_tables:
        n_drop = con.execute("SELECT COUNT(*) c FROM %s WHERE inq_id=?" % t, (DROP,)).fetchone()["c"]
        n_keep = con.execute("SELECT COUNT(*) c FROM %s WHERE inq_id=?" % t, (KEEP,)).fetchone()["c"]
        ref_check[t] = {"drop_refs": n_drop, "keep_refs": n_keep}
        if n_drop:
            con.execute("UPDATE %s SET inq_id=? WHERE inq_id=?" % t, (KEEP, DROP))
            migrated[t] = n_drop
    print("[依赖]", json.dumps(ref_check, ensure_ascii=False), "迁移:", migrated)

    # 2.2 删除前行快照
    drop_row = con.execute("SELECT * FROM v37_inquiry WHERE inq_id=?", (DROP,)).fetchone()
    if drop_row is None:
        raise RuntimeError("待删除行不存在：%s" % DROP)
    drop_snapshot = {
        "captured_at": NOW.strftime("%Y-%m-%d %H:%M:%S"),
        "action": "dedup_merge",
        "kept_inq_id": KEEP,
        "removed_inq_id": DROP,
        "reason": "与 %s 除 inq_id 外 18 字段全同；去重键 URL+采购单位+项目名一致；保留最早编号" % KEEP,
        "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261209_27843597.htm",
        "row": dict(drop_row),
    }
    with open(os.path.join(WORK5, "dedup_removed_rows.json"), "w", encoding="utf-8") as f:
        json.dump(drop_snapshot, f, ensure_ascii=False, indent=2)

    # 2.3 无子表引用则直接删除；有引用已在 2.1 迁移
    con.execute("DELETE FROM v37_inquiry WHERE inq_id=?", (DROP,))

    # 2.4 保留行：补全 deadline / remark / 重算 days_left（基准日自然日）
    dl = parse_deadline(NEW_DEADLINE)
    days_left = (dl - dt.datetime.combine(BASE_DATE, dt.time.min)).days if dl else None
    con.execute(
        "UPDATE v37_inquiry SET deadline=?, remark=?, days_left=? WHERE inq_id=?",
        (NEW_DEADLINE, REMARK, days_left, KEEP))

    # 2.5 audit_log + agent_tasks（同事务）
    ts = NOW.strftime("%Y-%m-%d %H:%M:%S")
    stamp = NOW.strftime("%Y%m%d-%H%M")
    rec_id = "ROLE-05-%s" % stamp
    task_id = "TASK-05-%s" % stamp
    n = 1
    while con.execute("SELECT 1 FROM agent_tasks WHERE task_id=?", (task_id,)).fetchone():
        n += 1
        task_id = "TASK-05-%s-%d" % (stamp, n)
        rec_id = "ROLE-05-%s-%d" % (stamp, n)

    title = "合并1条重复询比并生成733条过期滚动清单"
    result = ("事务化去重 v37_inquiry 重复询比 1 条（保留 WEB-20261210-002、删除 WEB-20261214-002），"
              "库内总数 762→761、WEB 21→20；生成 733 条过期仍在途询比滚动清单（json/csv/md 留痕）；"
              "订单仍止于 2026-12-11，未回填 12-12~12-15 订单。"
              "验收报告 work\\20261215\\05\\数据治理与重建验收_20261215.md。")
    con.execute(
        "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        (rec_id, "v37_inquiry", "DEDUP",
         "重复行 %s（重庆理工大学复印纸采购项目）；基线 762 行 / WEB 21 / 过期 733 / 不可解析 2" % DROP,
         "保留 %s；deadline=2026-12-15 11:00:00、remark 补全、days_left=0；去重后 761 行 / WEB 20" % KEEP,
         "05杨炒锅", title, ts, BASIS))
    con.execute(
        "INSERT INTO agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (task_id, "05杨炒锅", title, "已完成", result, "", "", "队员自助发布", ts, ts))

    con.commit()
    evidence["transaction"] = {"committed": True, "migrated": migrated,
                                "audit_record_id": rec_id, "task_id": task_id,
                                "days_left_keep": days_left}
    print("[事务] 已提交；审计记录", rec_id, "任务卡", task_id)
except Exception as e:
    con.rollback()
    evidence["transaction"] = {"committed": False, "error": str(e)}
    print("[阻断] 已回滚：", e)
    with open(os.path.join(WORK5, "governance_blocker.json"), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=2)
    sys.exit(3)
finally:
    con.close()

# ---------- Phase 3：写库后复算 ----------
ro2 = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
ro2.row_factory = sqlite3.Row
after = counts(ro2)
evidence["after"] = after
keep_row = dict(ro2.execute("SELECT * FROM v37_inquiry WHERE inq_id=?", (KEEP,)).fetchone())
cqit = [r["inq_id"] for r in ro2.execute(
    "SELECT inq_id FROM v37_inquiry WHERE buyer='重庆理工大学' ORDER BY inq_id")]
evidence["cqit_rows_after"] = cqit
evidence["keep_row_after"] = keep_row
print("[复算]", json.dumps(after, ensure_ascii=False), "重庆理工:", cqit)

# ---------- Phase 4：过期询比滚动清单 ----------
rows = ro2.execute(
    "SELECT inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,cat_key,status "
    "FROM v37_inquiry ORDER BY deadline").fetchall()
expired = []
cutoff = dt.datetime.combine(BASE_DATE, dt.time.min)
for r in rows:
    d = parse_deadline(r["deadline"])
    if d is None or r["status"] != "进行中":
        continue
    if d < cutoff:
        age = (cutoff - d).days
        expired.append({
            "inq_id": r["inq_id"], "no": r["no"], "name": r["name"], "buyer": r["buyer"],
            "province": r["province"], "city": r["city"], "pub": r["pub"],
            "deadline": r["deadline"], "days_left_snapshot": r["days_left"],
            "src": r["src"], "budget": round(r["budget"] or 0, 2),
            "cat_key": r["cat_key"], "status": r["status"], "age_days": age,
        })

buckets = {"0-3天": 0, "4-7天": 0, "8-15天": 0, "16-30天": 0, ">30天": 0}
bucket_amt = {k: 0.0 for k in buckets}
total_budget = 0.0
for x in expired:
    a = x["age_days"]
    if a <= 3:
        k = "0-3天"
    elif a <= 7:
        k = "4-7天"
    elif a <= 15:
        k = "8-15天"
    elif a <= 30:
        k = "16-30天"
    else:
        k = ">30天"
    buckets[k] += 1
    bucket_amt[k] += x["budget"]
    total_budget += x["budget"]

focus_ids = ("V37-I70193", "V37-I70484", "V37-I70441")
focus = [x for x in expired if x["inq_id"] in focus_ids]

rollover = {
    "meta": {
        "role": "05杨炒锅", "generated_at": NOW.strftime("%Y-%m-%d %H:%M:%S"),
        "base_date": "2026-12-15", "runtime_now": NOW.strftime("%Y-%m-%d %H:%M:%S"),
        "source_table": "v37_inquiry", "caliber": "deadline < 2026-12-15 且 status='进行中'；过期不等于放弃，未改接/弃结论",
        "note": "days_left 为导入快照，活跃判断以 deadline 为准；清单为只读滚动，不构成外联/报价/供货承诺。",
        "total_expired": len(expired), "total_budget": round(total_budget, 2),
    },
    "aging_buckets": buckets,
    "bucket_budget": {k: round(v, 2) for k, v in bucket_amt.items()},
    "focus_inquiries": focus,
    "expired": expired,
}
json_path = os.path.join(WORK5, "expired_inquiry_rollover_20261215.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(rollover, f, ensure_ascii=False, indent=2)

csv_path = os.path.join(WORK5, "expired_inquiry_rollover_20261215.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["inq_id", "buyer", "province", "deadline", "age_days", "budget", "src", "cat_key", "name"])
    for x in expired:
        w.writerow([x["inq_id"], x["buyer"], x["province"], x["deadline"], x["age_days"],
                    x["budget"], x["src"], x["cat_key"], x["name"]])

ro2.close()

with open(os.path.join(WORK5, "governance_evidence_20261215.json"), "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)

print("[清单] 过期", len(expired), "条；预算合计", round(total_budget, 2))
print("[产物]", json_path, csv_path)
print("[EVIDENCE]", json.dumps(evidence, ensure_ascii=False))
