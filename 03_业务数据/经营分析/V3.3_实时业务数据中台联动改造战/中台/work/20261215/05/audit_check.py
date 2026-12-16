# -*- coding: utf-8 -*-
import sqlite3, os
ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
db = os.path.join(ZT, 'data', 'ops.db')
con = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
cur = con.cursor()
print('--- audit_log 20261215 ---')
for r in cur.execute("""SELECT record_id,table_name,change_type,role,task,changed_at
    FROM audit_log WHERE record_id LIKE '%20261215%' OR task LIKE '%20261215%'
    ORDER BY changed_at DESC LIMIT 15"""):
    print(r)
print('--- batch status ---')
for r in cur.execute("SELECT status,COUNT(*) FROM v37_orders WHERE batch_note LIKE '%20261215%' GROUP BY status"):
    print(r)
print('--- batch status_code dist ---')
for r in cur.execute("SELECT status_code,COUNT(*) FROM v37_orders WHERE batch_note LIKE '%20261215%' GROUP BY status_code"):
    print(r)
con.close()
