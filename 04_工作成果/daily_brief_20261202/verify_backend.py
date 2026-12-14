# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()
print("== backend_monthly 合计行 ==")
for r in c.execute("SELECT period, order_cnt, ROUND(amt,2) amt, finished_cnt, intransit_cnt, canceled_cnt FROM backend_monthly WHERE source='合计' ORDER BY period"):
    print(f"  {r['period']}: {r['order_cnt']}单 {r['amt']}元 完成{r['finished_cnt']} 在途{r['intransit_cnt']} 取消{r['canceled_cnt']}")
print("\n== 分来源行数 ==")
for r in c.execute("SELECT source, COUNT(*) n, ROUND(SUM(amt),2) amt FROM backend_monthly WHERE source!='合计' GROUP BY source"):
    print(f"  {r['source']}: {r['n']}行 {r['amt']}元")
print("\n== 最新报告登记 ==")
for r in c.execute("SELECT report_id, title, period, confidence, created_at FROM analysis_reports ORDER BY created_at DESC LIMIT 3"):
    print(" ", dict(r))
con.close()
