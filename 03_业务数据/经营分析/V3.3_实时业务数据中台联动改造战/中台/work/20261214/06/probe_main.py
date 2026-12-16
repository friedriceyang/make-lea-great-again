# -*- coding: utf-8 -*-
import sqlite3, sys, io, re, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
cur = con.cursor()
TODAY = '2026-12-14'

def sec(title):
    print('\n' + '='*10 + ' ' + title + ' ' + '='*10)

# 1) agent_tasks today
sec('1) agent_tasks today')
rows = cur.execute("""SELECT task_id,role,title,status,created_at,updated_at,
    COALESCE(LENGTH(result),0), result FROM agent_tasks
    WHERE date(updated_at)=? ORDER BY updated_at""", (TODAY,)).fetchall()
print('count today =', len(rows))
for r in rows:
    tid,role,title,status,created,updated,rlen,result = r
    res = result or ''
    has_list = bool(re.search(r'\d{4,}|\.jd\.com|\.gov\.cn|JDJY|JW\d{5,}|cus_|cust', res))
    kind = '清单/执行证据' if has_list else '无明细摘要'
    print(f'[{updated}] role={role} status={status} rlen={rlen} {kind}')
    print(f'    title={title}')
    print(f'    result_head={res[:120]!r}')

# role / status summary
sec('1b) agent_tasks role x status today')
for r in cur.execute("""SELECT role,status,COUNT(*) FROM agent_tasks
    WHERE date(updated_at)=? GROUP BY role,status ORDER BY role""", (TODAY,)):
    print(r)

# 2) audit_log today
sec('2) audit_log today')
al = cur.execute("""SELECT log_id,role,change_type,record_id,changed_at,COALESCE(basis,'')
    FROM audit_log WHERE date(changed_at)=? ORDER BY changed_at""", (TODAY,)).fetchall()
print('count today =', len(al))
for r in al:
    print(r)
sec('2b) audit_log role x change_type today')
for r in cur.execute("""SELECT role,change_type,COUNT(*) FROM audit_log
    WHERE date(changed_at)=? GROUP BY role,change_type ORDER BY role""", (TODAY,)):
    print(r)
# time distribution by hour
sec('2c) audit_log hourly today')
for r in cur.execute("""SELECT substr(changed_at,12,2) h, COUNT(*) FROM audit_log
    WHERE date(changed_at)=? GROUP BY h ORDER BY h""", (TODAY,)):
    print(r)

# 3) v37_inquiry
sec('3) v37_inquiry')
print('total =', cur.execute('SELECT COUNT(*) FROM v37_inquiry').fetchone()[0])
print('max pub =', cur.execute('SELECT MAX(pub) FROM v37_inquiry').fetchone()[0])
print('min pub =', cur.execute('SELECT MIN(pub) FROM v37_inquiry').fetchone()[0])
sec('3b) v37_inquiry daily pub distribution (last 12)')
for r in cur.execute("""SELECT substr(pub,1,10) d, COUNT(*) FROM v37_inquiry
    GROUP BY d ORDER BY d DESC LIMIT 12"""):
    print(r)
sec('3c) deadline >= today')
print('deadline >= today =', cur.execute("SELECT COUNT(*) FROM v37_inquiry WHERE deadline >= ?", (TODAY,)).fetchone()[0])
print('deadline null/empty =', cur.execute("SELECT COUNT(*) FROM v37_inquiry WHERE deadline IS NULL OR deadline=''").fetchone()[0])
sec('3d) v37_inquiry last 5 by pub')
for r in cur.execute("SELECT inq_id,buyer,province,pub,deadline,name FROM v37_inquiry ORDER BY pub DESC LIMIT 5"):
    print(r)

# 4) tenders + tender_matches
sec('4) tenders content')
for r in cur.execute("SELECT tender_id,title,buyer,province,publish_date,verify_status,match_status,is_test,source FROM tenders"):
    print(r)
sec('4b) tender_matches -> tender_id distribution')
for r in cur.execute("SELECT tender_id,COUNT(*) FROM tender_matches GROUP BY tender_id ORDER BY 2 DESC"):
    print(r)
print('tender_matches total =', cur.execute('SELECT COUNT(*) FROM tender_matches').fetchone()[0])
print('distinct tender_id in matches =', cur.execute('SELECT COUNT(DISTINCT tender_id) FROM tender_matches').fetchone()[0])
sec('4c) matches role/status')
for r in cur.execute("SELECT role,status,COUNT(*) FROM tender_matches GROUP BY role,status"):
    print(r)

# 5) action_cards entry; customers research_status
sec('5) action_cards entry length')
for r in cur.execute("SELECT card_id,cust_id,role,COALESCE(LENGTH(entry),0),status,created_at FROM action_cards ORDER BY card_id"):
    print(r)
sec('5b) customers research_status distribution')
for r in cur.execute("SELECT research_status,COUNT(*) FROM customers GROUP BY research_status"):
    print(r)
print('total customers =', cur.execute('SELECT COUNT(*) FROM customers').fetchone()[0])
print('未研究/待建档 count =', cur.execute("SELECT COUNT(*) FROM customers WHERE research_status IN ('未研究','待建档')").fetchone()[0])

con.close()
