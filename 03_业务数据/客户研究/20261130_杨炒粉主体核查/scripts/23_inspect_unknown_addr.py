# -*- coding: utf-8 -*-
"""23 拉取 13 户待复判主体在 v37_orders 的收货地址、来源渠道、品类，供逐户判定。"""
import sys, io, os, sqlite3, pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
TARGETS = {
    "S-027": "B2480-SCQ119", "S-028": "B4053-HNA467", "S-029": "B3933-GDA624",
    "S-034": "B3077-HBH444", "S-035": "B3602-SCA472", "S-042": "B2569-ZJB208",
    "S-043": "B3230-BJA465", "S-046": "B3289-TJA348", "S-049": "B2567-LNB206",
    "S-053": "B3524-SCA470", "S-060": "B1466-FJD045", "S-062": "B2759-HEA387",
    "S-064": "B2821-HLM406",
}
con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("PRAGMA table_info(v37_orders)")
cols = [r[1] for r in cur.fetchall()]
print("列:", cols)

for sid, code in TARGETS.items():
    cur.execute("SELECT * FROM v37_orders WHERE cust_id=?", (code,))
    rows = cur.fetchall()
    print("\n====", sid, code, "行数", len(rows))
    if not rows:
        continue
    df = pd.DataFrame(rows, columns=cols)
    addr_col = next((c for c in cols if "地址" in c or "addr" in c.lower()), None)
    src_col = next((c for c in cols if "source" in c.lower() or "渠道" in c or "平台" in c), None)
    name_col = next((c for c in cols if "名称" in c and "收货" in c), None)
    for _, r in df.iterrows():
        print(" -", r[src_col] if src_col else "", "|", r[addr_col] if addr_col else "", "|", str(r.get("商品名称", ""))[:40])
