# -*- coding: utf-8 -*-
import csv, collections, sqlite3

CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))

def amt(r):
    try: return float(r["订单金额"] or 0)
    except: return 0.0

def bucket(status):
    if "取消" in status: return "canceled"
    if "完成" in status: return "finished"
    return "intransit"

agg = collections.defaultdict(lambda: collections.defaultdict(lambda: [0,0.0]))
for r in rows:
    m = r["下单时间"][:7]
    b = bucket(r["状态"])
    agg[m][b][0]+=1; agg[m][b][1]+=amt(r)

for m in sorted(agg):
    print(f"\n== CSV {m} ==")
    tot=[0,0.0]
    for b in ["finished","intransit","canceled"]:
        c,a=agg[m][b]; tot[0]+=c; tot[1]+=a
        print(f"  {b}: {c} 单 / {round(a,2)}")
    print(f"  合计: {tot[0]} 单 / {round(tot[1],2)}")

con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
print("\n== backend_monthly 入库(补齐批次) ==")
for r in con.execute("SELECT period,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly WHERE source LIKE '%补齐20261202%' ORDER BY period,source"):
    print(dict(r))
con.close()
