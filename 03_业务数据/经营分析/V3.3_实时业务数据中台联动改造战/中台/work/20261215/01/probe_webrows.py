#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读：列出 v37_inquiry 中非 crcc 行，核对 05 回填后库内 web 标讯是否有漏配。"""
import sqlite3
DB = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db'
c = sqlite3.connect(DB, timeout=10)
rows = c.execute("select inq_id, name, buyer, province, city, pub, deadline, src from v37_inquiry where src!='crcc' order by inq_id").fetchall()
print('non-crcc rows:', len(rows))
for r in rows:
    print(' | '.join(str(x or '') for x in r))
c.close()
