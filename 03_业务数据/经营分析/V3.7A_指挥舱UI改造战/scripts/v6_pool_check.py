# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); cur = con.cursor()
# 活跃记录内同客户重复
dup = cur.execute("""SELECT cust_id, COUNT(*) c FROM action_pool
  WHERE status='内部研究待验证' GROUP BY cust_id HAVING c>1""").fetchall()
print("活跃内重复客户:", dup if dup else "无")
# 关联记录指向完整性
rel = cur.execute("""SELECT pool_id,cust_id,next_action FROM action_pool
  WHERE status='已合并·关联主记录'""").fetchall()
for r in rel: print("关联:", r)
# 主记录是否存在
for pid,_,_ in rel:
    tgt = pid.replace("V36","V37")
    # 手动取 next_action 中的主记录号
# 校验 next_action 引用的主记录存在
import re
for pid,cust,na in rel:
    m = re.search(r"POOL-V37-\d+", na or "")
    if m:
        exists = cur.execute("SELECT status FROM action_pool WHERE pool_id=?", (m.group(0),)).fetchone()
        print(pid, "->", m.group(0), "存在" if exists else "缺失!", exists)
con.close()
