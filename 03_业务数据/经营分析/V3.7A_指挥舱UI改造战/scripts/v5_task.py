# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-29 14:10:00"
con = sqlite3.connect(DB); cur = con.cursor()
exist = {r[0] for r in cur.execute("SELECT task_id FROM agent_tasks").fetchall()}
tid = "TASK-V5-001"
if tid not in exist:
    cur.execute("""INSERT INTO agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (tid,"05杨炒锅/00杨炒饭","商机池重复记录核查与合并治理","已完成",
         "核查 B3703/B3797/B4053 各2条记录，判定均为同一客户同一存量深耕机会的双批次重复观察；建立3条主记录（POOL-V37-003/005/001），3条原记录（POOL-V36-005/001/006）关联化保留。治理前活跃25，治理后活跃22、关联记录3；物理行25不变，原始记录与审计保留，未删除、未覆盖历史状态。",
         "B3703-HLA462,B3797-YNA570,B4053-HNA467","","V5商机池治理专项",NOW,NOW))
    cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)""",
        (tid,"agent_tasks","INSERT","无","任务 TASK-V5-001 已完成","05杨炒锅","V5 台账回填",NOW,"治理结果回填既有中台"))
con.commit()
print("tasks", cur.execute("SELECT COUNT(*) FROM agent_tasks").fetchone()[0])
con.close()
