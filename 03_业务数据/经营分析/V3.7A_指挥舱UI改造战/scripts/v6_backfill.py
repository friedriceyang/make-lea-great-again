# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-29 21:16:00"
con = sqlite3.connect(DB); cur = con.cursor()
exist = {r[0] for r in cur.execute("SELECT task_id FROM agent_tasks").fetchall()}
tid = "TASK-V6-001"
if tid not in exist:
    cur.execute("""INSERT INTO agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (tid,"00杨炒饭/01杨炒面/05杨炒锅","全员开工巡检：公开标讯复核+商机池一致性+定时任务核对","已完成",
         "1) 01复核观察池4条：武汉WHZC-2026-00135-KJ00009截止11-30 09:30临期、天津TGPC-2026-KA-0020截止12-02 08:30、荆州JZSJ-202611-JZ007截止12-22 09:00，均要求厂家或唯一授权供应商身份；湖南2027框架仍为征求意见预告(P3)。两轮公开检索无新增有效窗口，其余命中均已过期或已中标闭环。2) 05巡检action_pool：活跃22条无同客户重复，3条关联记录指向主记录均存在；订单指纹未变(2221行/正向7,028,251.08/红冲14行-123,371.48/77户)。3) 定时任务2条无重复，均Active未运行，下次11-30 08:30/17:00，本地LEASTUPID，截止12-04 17:30；未触发前不标记成功。",
         "观察池4条","","V6全员开工巡检",NOW,NOW))
    cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)""",
        (tid,"agent_tasks","INSERT","无","TASK-V6-001 巡检完成并回填","00杨炒饭","V6 全员开工",NOW,"库内实读+公开公告原文复核"))
con.commit()
print("tasks", cur.execute("SELECT COUNT(*) FROM agent_tasks").fetchone()[0])
print("audit", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
con.close()
