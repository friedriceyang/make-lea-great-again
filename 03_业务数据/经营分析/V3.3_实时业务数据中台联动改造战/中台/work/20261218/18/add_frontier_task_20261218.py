# -*- coding: utf-8 -*-
"""2026-12-18 18:00 前沿资讯加更留痕：归档新增条目并写入 01 岗任务卡。"""
import datetime
import json
import os
import shutil
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W18 = os.path.join(ZT, "work", "20261218", "18")
os.makedirs(W18, exist_ok=True)
SRC_ADD = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.sessions\38456853170776066\agents\m_0cwGtOlI69w\frontier_add_20261218.json"
DST_ADD = os.path.join(W18, "frontier_add_20261218.json")
shutil.copyfile(SRC_ADD, DST_ADD)

DB = os.path.join(ZT, "data", "ops.db")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
BAK = os.path.join(ZT, "data", "backups", "ops.db.bak_20261218_frontier_" + datetime.datetime.now().strftime("%H%M%S"))
os.makedirs(os.path.dirname(BAK), exist_ok=True)
shutil.copy2(DB, BAK)

items = json.load(open(DST_ADD, encoding="utf-8"))
tid = "TASK-01-20261218-1756"
result = ("完成7条已核原文热点加更并回填前沿资讯，当日热点库合计16条；产物：%s；"
          "已更新 reports/热点_20261218.json 与 nightcity/data/frontier.json" % DST_ADD)
con = sqlite3.connect(DB)
cur = con.cursor()
old = cur.execute("select task_id from agent_tasks where task_id=?", (tid,)).fetchone()
if old:
    cur.execute("""update agent_tasks set role=?,title=?,status=?,result=?,related_card=?,source=?,updated_at=? where task_id=?""",
                ("01杨炒面", "前沿资讯当日加更并回填看板", "已完成", result, "商机获客", "01自行发布", NOW, tid))
else:
    cur.execute("""insert into agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
                   values(?,?,?,?,?,?,?,?,?,?)""",
                (tid, "01杨炒面", "前沿资讯当日加更并回填看板", "已完成", result, "", "商机获客", "01自行发布", NOW, NOW))
con.commit()
print("backup", os.path.basename(BAK), "task", tid, "items", len(items), "now", NOW)
print("01 cards today", cur.execute("select count(*) from agent_tasks where date(updated_at)='2026-12-18' and role like '01%'").fetchone()[0])
con.close()