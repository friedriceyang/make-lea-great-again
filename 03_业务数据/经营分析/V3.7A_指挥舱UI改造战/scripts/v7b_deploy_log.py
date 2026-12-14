# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-30 09:36:00"
con = sqlite3.connect(DB); cur = con.cursor()
cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES(?,?,?,?,?,?,?,?,?)""",
 ("SCAN-V7B-DEPLOY","data/data.js;data/snapshot.json","EXPORT",
  "展示快照为 2026-11-29 11:05 导出；本次晨间扫描回填后需刷新展示层",
  "由 ops.db 重导出 snapshot.json/data.js 并补聚合 dash 段；指纹未回归：702.83万/2207笔/77户/复购67/机会62/客单价3184.53；本地静态服务 127.0.0.1:8899 发布，只读展示，未写外部系统",
  "00杨炒饭","V7B 中台展示层发布",NOW,"库内实读 ops.db + 既有导出脚本 export_snapshot.py / v37a_stage2_dash.py；原始订单只读"))
con.commit()
print("audit_log 总数", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
con.close()
