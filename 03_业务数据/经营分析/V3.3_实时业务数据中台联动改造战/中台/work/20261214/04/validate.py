# -*- coding: utf-8 -*-
import json, os, re, sqlite3
OUT = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/04'
DB = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db'
d = json.load(open(os.path.join(OUT,'staging_delivery.json'),encoding='utf-8'))
recs = json.load(open(os.path.join(OUT,'_records_all.json'),encoding='utf-8'))

print("JSON: 高",len(d['high']),"中",len(d['mid']),"低",d['low_count'],"合计",len(d['high'])+len(d['mid'])+d['low_count'])
print("全量记录:",len(recs))
print("对账:",d['reconcile_vs_backend'])

# md 附录行数
md = open(os.path.join(OUT,'04_交付风险_20261214.md'),encoding='utf-8').read()
appendix = md.split('附录：12月在途全量 92 单')[1].split('## ⑤')[0]
rows = [l for l in appendix.splitlines() if l.startswith('| 20') or l.startswith('| 3') or l.startswith('| 1')]
print("md 附录数据行:",len(rows))

# DB 独立复算在途
con=sqlite3.connect(f'file:{DB}?mode=ro',uri=True);c=con.cursor()
n,amt=c.execute("SELECT COUNT(*),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' AND status NOT IN ('完成','已取消')").fetchone()
print("DB 在途:",n,amt)
be=c.execute("SELECT intransit_cnt,intransit_amt FROM backend_monthly WHERE period='2026-12' AND source='合计'").fetchone()
print("backend:",be)

# 金额合计与DB一致性
print("记录金额合计:",round(sum(x['amount'] for x in recs),2))

# 抽查 5 单状态/金额
for code in ['3699255011015073','2026060101-4','352527742245','20261203213120918001','100050614050']:
    db=c.execute("SELECT amount,status,status_code,order_date,source FROM v37_orders WHERE order_code=?",(code,)).fetchone()
    sc=next(x for x in recs if x['order_code']==code)
    ok = (db[0]==sc['amount'] and db[1]==sc['status'] and (db[2] or '')==sc['status_code'] and db[4]==sc['source'])
    print(code,"OK" if ok else "MISMATCH", db, "->", sc['amount'],sc['risk'],sc['days'])
con.close()

# 工作目录产物
print("\n工作目录文件:")
for f in sorted(os.listdir(OUT)): print(" ", f)
