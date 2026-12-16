# -*- coding: utf-8 -*-
import sqlite3, json, sys
Z = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
con = sqlite3.connect("file:" + Z + r"\data\ops.db?mode=ro", uri=True)
cur = con.cursor()
cur.execute("select name from sqlite_master where type='table' order by name")
print("TABLES:", [r[0] for r in cur.fetchall()])
cur.execute("PRAGMA table_info(v37_inquiry)")
cols = [r[1] for r in cur.fetchall()]
print("v37_inquiry cols:", cols)
cur.execute("select count(*), max(pub) from v37_inquiry")
print("total/maxpub:", cur.fetchone())
cur.execute("select status,count(*) from v37_inquiry group by status")
print("status:", cur.fetchall())
cur.execute("select src,count(*) from v37_inquiry group by src order by 2 desc")
print("src:", cur.fetchall()[:20])
# sample rows
cur.execute("select * from v37_inquiry limit 2")
for r in cur.fetchall():
    print(dict(zip(cols, r)))
# yesterday's existing_filtered stats
y = json.load(open(Z + r"\data\inquiry_collect_20261215.json", encoding="utf-8"))
ef = y["existing_filtered"]
print("y existing_filtered:", len(ef), "valid:", len(y["existing_valid"]), "expired:", len(y["existing_expired"]))
from collections import Counter
print("cat_key:", Counter(x.get("cat_key") for x in ef))
print("src:", Counter(x.get("src") for x in ef))
print("paper_flag:", Counter(x.get("paper_flag") for x in ef))
print("existing_valid:", [(x["inq_id"], x["deadline"], x["name"][:30]) for x in y["existing_valid"]])
print("web_collected yesterday:")
for x in y["web_collected"]:
    print(" ", x["inq_id"], "|", x["deadline"], "|", x.get("deadline_type"), "|", x.get("expired"), "|", x["name"][:40])
print("web_expired yesterday:")
for x in y["web_expired"]:
    print(" ", x["inq_id"], "|", x["deadline"], "|", x.get("expired"), "|", x["name"][:40])
print("web_leads yesterday:")
for x in y["web_leads"]:
    print(" ", x["inq_id"], "|", x["deadline"], "|", x["name"][:40])
print("caliber:", json.dumps(y["caliber"], ensure_ascii=False))
print("meta:", json.dumps(y["meta"], ensure_ascii=False)[:800])