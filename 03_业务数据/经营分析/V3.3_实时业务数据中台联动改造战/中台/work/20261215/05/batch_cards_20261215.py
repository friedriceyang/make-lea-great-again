# -*- coding: utf-8 -*-
"""05 · 六岗任务卡批量补录：先备份 → 单事务插入 agent_tasks/audit_log，保留既有 05 卡。
不删业务数据、不改数字、不跑采集、不提交 Git。"""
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
NOW = dt.datetime.now()
TODAY = "2026-12-15"

# (role, 编号前缀, title, result, 子Agent ID, 产物相对路径)
CARDS = [
    ("00杨炒饭", "00", "调度5个真实子Agent并复核7岗证据",
     "形成1份调度证据与拆分/回执记录：work\\20261215\\00\\调度证据_20261215.md；"
     "子Agent：01 s_000mNz2uwVG、02 s_000mNJ9v4oJ、03 s_000mNJ9XRcc、04 s_000mNJ9kP63、"
     "05 s_000my3vSI5F、06 s_000mNJ9XmI0；05 已单独成卡。",
     "s_000mNz2uwVG", r"work\20261215\00\调度证据_20261215.md"),
    ("01杨炒面", "01", "核验3个临近节点并定位1组重复",
     "3条节点结论与1组去重证据：work\\20261215\\01\\临近节点核验_20261215.md；子Agent s_000mNz2uwVG。",
     "s_000mNz2uwVG", r"work\20261215\01\临近节点核验_20261215.md"),
    ("02杨炒粉", "02", "完成3家客户画像并识别7户红冲",
     "3条公开画像与7户红冲清单：work\\20261215\\02\\客户画像与风险初稿_20261215.md；子Agent s_000mNJ9v4oJ。",
     "s_000mNJ9v4oJ", r"work\20261215\02\客户画像与风险初稿_20261215.md"),
    ("03杨炒饼", "03", "形成3张APR审批选项与7项拍板问题",
     "3条审批实查与1份未发送授权草稿：work\\20261215\\03\\授权与切入草稿_20261215.md；子Agent s_000mNJ9XRcc。",
     "s_000mNJ9XRcc", r"work\20261215\03\授权与切入草稿_20261215.md"),
    ("04杨炒蛋", "04", "核查4日订单取数并确认1项登录阻断",
     "1份未取数阻断报告（未写成已取数）：work\\20261215\\04\\订单取数_20261215.md；"
     "子Agent s_000mNJ9kP63。订单仍止于2026-12-11，未回填12-12~12-15。",
     "s_000mNJ9kP63", r"work\20261215\04\订单取数_20261215.md"),
    ("06杨炒勺", "06", "复算762条询比与188单并定位5项差异",
     "1份只读复算报告：work\\20261215\\06\\经营复算_20261215.md；子Agent s_000mNJ9XmI0。",
     "s_000mNJ9XmI0", r"work\20261215\06\经营复算_20261215.md"),
]

# 0. 前置核对：六份产物存在、非空、今日 mtime
pre = []
for role, _pref, _t, _r, _sid, rel in CARDS:
    p = os.path.join(BASE, rel)
    if not os.path.isfile(p):
        print("BLOCK 产物缺失:", role, rel); sys.exit(3)
    st = os.stat(p)
    mt = dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    if st.st_size == 0 or not mt.startswith(TODAY):
        print("BLOCK 产物非空/日期异常:", role, st.st_size, mt); sys.exit(3)
    pre.append({"role": role, "path": rel, "size": st.st_size, "mtime": mt})

# 1. 备份
os.makedirs(BACKUP_DIR, exist_ok=True)
bak_name = "ops.db.bak_%s" % NOW.strftime("%Y%m%d_%H%M%S")
bak_path = os.path.join(BACKUP_DIR, bak_name)
shutil.copy2(DB, bak_path)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

backup = {"path": bak_path, "size": os.stat(bak_path).st_size, "sha256": sha256_file(bak_path)}
print("[备份]", backup)

# 2. 只读基线：既有 05 卡与询比/订单计数
ro = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
ro.row_factory = sqlite3.Row
before_cards = ro.execute(
    "SELECT role, task_id FROM agent_tasks WHERE task_id LIKE 'TASK-%-20261215-%' ORDER BY role").fetchall()
before = {
    "today_cards": [dict(x) for x in before_cards],
    "inquiry_total": ro.execute("SELECT COUNT(*) n FROM v37_inquiry").fetchone()["n"],
    "orders_max": ro.execute("SELECT MAX(order_date) m FROM v37_orders").fetchone()["m"],
    "orders_cnt": ro.execute("SELECT COUNT(*) n FROM v37_orders").fetchone()["n"],
}
# 驻马店疑似重复对字段对照（只读，不在本轮删除）
zzd = {}
for iid in ("WEB-20261210-001", "WEB-20261214-001"):
    r = ro.execute("SELECT * FROM v37_inquiry WHERE inq_id=?", (iid,)).fetchone()
    zzd[iid] = dict(r) if r else None
ro.close()

# 3. 单事务插入
con = sqlite3.connect(DB, timeout=15)
con.row_factory = sqlite3.Row
evidence = {"generated_at": NOW.strftime("%Y-%m-%d %H:%M:%S"), "role": "05杨炒锅",
            "backup": backup, "before": before, "inserted": [], "zzd_pair": zzd}
try:
    con.execute("BEGIN IMMEDIATE")
    ts = NOW.strftime("%Y-%m-%d %H:%M:%S")
    stamp = NOW.strftime("%Y%m%d-%H%M")
    basis = "；".join(x[5] for x in CARDS)
    for role, pref, title, result, sid, rel in CARDS:
        task_id = "TASK-%s-%s" % (pref, stamp)
        rec_id = "ROLE-%s-%s" % (pref, stamp)
        n = 1
        while con.execute("SELECT 1 FROM agent_tasks WHERE task_id=?", (task_id,)).fetchone():
            n += 1
            task_id = "TASK-%s-%s-%d" % (pref, stamp, n)
            rec_id = "ROLE-%s-%s-%d" % (pref, stamp, n)
        con.execute(
            "INSERT INTO agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            (task_id, role, title, "已完成", result, "", "", "05批量补录", ts, ts))
        con.execute(
            "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (rec_id, "agent_tasks", "CARD",
             "补录前当日任务卡 %d 张；业务询比/订单数据未改动" % len(before["today_cards"]),
             "补录 %s 当日任务卡；产物 %s；子Agent %s" % (role, rel, sid),
             role, title, ts, basis))
        evidence["inserted"].append({"role": role, "task_id": task_id, "record_id": rec_id,
                                    "artifact": rel, "sub_agent": sid})
    con.commit()
    evidence["committed"] = True
    print("[事务] 已提交，插入 %d 张卡" % len(evidence["inserted"]))
except Exception as e:
    con.rollback()
    evidence["committed"] = False
    evidence["error"] = str(e)
    print("[阻断] 已回滚:", e)
    with open(os.path.join(WORK5, "batch_cards_blocker.json"), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=2)
    sys.exit(3)
finally:
    con.close()

# 4. 写库后复算
ro2 = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
ro2.row_factory = sqlite3.Row
after_cards = ro2.execute(
    "SELECT role, task_id FROM agent_tasks WHERE task_id LIKE 'TASK-%-20261215-%' ORDER BY role").fetchall()
evidence["after"] = {
    "today_cards": [dict(x) for x in after_cards],
    "inquiry_total": ro2.execute("SELECT COUNT(*) n FROM v37_inquiry").fetchone()["n"],
    "orders_max": ro2.execute("SELECT MAX(order_date) m FROM v37_orders").fetchone()["m"],
    "orders_cnt": ro2.execute("SELECT COUNT(*) n FROM v37_orders").fetchone()["n"],
}
ro2.close()
print("[复算]", json.dumps(evidence["after"], ensure_ascii=False))

with open(os.path.join(WORK5, "batch_cards_evidence_20261215.json"), "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)
