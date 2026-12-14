# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect(DB); cur = con.cursor()
print("pool total", cur.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0])
print("active", cur.execute("SELECT COUNT(*) FROM action_pool WHERE status='内部研究待验证'").fetchone()[0])
print("merged", cur.execute("SELECT COUNT(*) FROM action_pool WHERE status='已合并·关联主记录'").fetchone()[0])
print("audit", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
print("active distinct cust", cur.execute("SELECT COUNT(DISTINCT cust_id) FROM action_pool WHERE status='内部研究待验证'").fetchone()[0])
# 独立记录完整性：未在三户名单内的记录状态
for r in cur.execute("SELECT pool_id,cust_id,status FROM action_pool WHERE cust_id NOT IN ('B3703-HLA462','B3797-YNA570','B4053-HNA467') ORDER BY pool_id").fetchall():
    print(tuple(r))
con.close()
