# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
c = con.cursor()

for t in ("orders", "v37_orders"):
    print("=" * 60)
    print("TABLE", t)
    cols = [r[1] for r in c.execute(f'PRAGMA table_info("{t}")')]
    print("COLS:", cols)
    n = c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    print("ROWS:", n)
    amtcol = "amt" if "amt" in cols else ("order_price" if "order_price" in cols else None)
    timecol = None
    for cand in ("period", "order_time", "orderTime", "date", "create_time", "month", "order_date"):
        if cand in cols:
            timecol = cand; break
    if timecol and amtcol:
        print(" -- by", timecol)
        for r in c.execute(f'SELECT "{timecol}" AS m, COUNT(*) AS n, ROUND(SUM(CAST("{amtcol}" AS REAL)),2) AS amt FROM "{t}" GROUP BY "{timecol}" ORDER BY m'):
            print("  ", dict(r))
        if "channel" in cols:
            print(" -- by channel")
            for r in c.execute(f'SELECT "{timecol}" AS m, channel, COUNT(*) AS n, ROUND(SUM(CAST("{amtcol}" AS REAL)),2) AS amt FROM "{t}" GROUP BY "{timecol}", channel ORDER BY m, channel'):
                print("  ", dict(r))
    else:
        for r in c.execute(f'SELECT * FROM "{t}" LIMIT 2'):
            print("  ", dict(r))
con.close()
