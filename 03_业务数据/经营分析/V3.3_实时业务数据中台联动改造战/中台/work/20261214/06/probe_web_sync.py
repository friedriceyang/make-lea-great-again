# -*- coding: utf-8 -*-
import sqlite3, sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
cur = con.cursor()
doc = json.load(open(r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/inquiry_collect_20261214.json', encoding='utf-8'))
db_ids = {r[0] for r in cur.execute("SELECT inq_id FROM v37_inquiry")}
print('DB v37_inquiry inq_id prefixes sample:', sorted(db_ids)[:3])
web = doc.get('web_collected', [])
in_db = [x['inq_id'] for x in web if x['inq_id'] in db_ids]
not_db = [x['inq_id'] for x in web if x['inq_id'] not in db_ids]
print('web_valid in DB =', len(in_db), in_db)
print('web_valid NOT in DB =', len(not_db), not_db)
leads = doc.get('web_leads', [])
lead_not = [x['inq_id'] for x in leads if x['inq_id'] not in db_ids]
print('leads NOT in DB =', len(lead_not))
# any WEB- ids in DB at all?
web_in_db = sorted(i for i in db_ids if i.startswith('WEB-') or i.startswith('LEAD-'))
print('WEB/LEAD ids present in DB =', web_in_db)
con.close()
