# -*- coding: utf-8 -*-
import pandas as pd, sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

dirp = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
for fn in ("本地_202611_杨帆明细.csv",):
    p = os.path.join(dirp, fn)
    f = pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    print("==", fn, "行数", len(f), "列", list(f.columns))
    dc = [c for c in f.columns if "日期" in c]
    if dc:
        print("  日期 min/max:", f[dc[0]].min(), f[dc[0]].max())
        tail = f[f[dc[0]].str[:10].isin(["2026-11-29", "2026-11-30"])]
        print("  29/30 行:", len(tail))

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
con = sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)
c = con.cursor()
for t in ("orders", "v37_orders", "v37_inquiry"):
    cols = [r[1] for r in c.execute(f'PRAGMA table_info("{t}")')]
    print("==", t, "列:", cols)
    dc = next((x for x in cols if "日期" in x or "date" in x.lower()), None)
    if dc:
        n29 = c.execute(f'SELECT COUNT(*) FROM "{t}" WHERE substr("{dc}",1,10) IN ("2026-11-29","2026-11-30")').fetchone()[0]
        mx = c.execute(f'SELECT MAX("{dc}") FROM "{t}"').fetchone()[0]
        print("  max", mx, " 29/30 行:", n29)
con.close()
