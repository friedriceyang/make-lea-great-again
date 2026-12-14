# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
con = sqlite3.connect('file:'+DB+'?mode=ro', uri=True)
cur = con.cursor()
print([r[1] for r in cur.execute("PRAGMA table_info(orders)")])
con.close()
