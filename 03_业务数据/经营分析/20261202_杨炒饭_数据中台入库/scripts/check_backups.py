# -*- coding: utf-8 -*-
import sqlite3, os, glob
BD = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\backup"
for f in sorted(glob.glob(os.path.join(BD, "*.db"))):
    try:
        c = sqlite3.connect(f)
        n = {}
        for t in ["v37_orders", "orders", "backend_monthly", "audit_log"]:
            n[t] = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        cols = [r[1] for r in c.execute("PRAGMA table_info(v37_orders)")]
        has_new = "batch_note" in cols
        print(os.path.basename(f), n, "batch_note列:", has_new, "size:", os.path.getsize(f))
        c.close()
    except Exception as e:
        print(os.path.basename(f), "ERR", e)
