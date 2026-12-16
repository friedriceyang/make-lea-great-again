# -*- coding: utf-8 -*-
# 只读：统计重庆理工重复项在 db 与 data/*.json 中的出现范围；不写任何文件。
import sqlite3, json, sys, os, glob, re

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")

URL_LIG = "t20261209_27843597"
URL_GS = "t20261210_27854817"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("== v37_inquiry 重庆理工 ==")
for r in cur.execute("SELECT inq_id,name,buyer,pub,deadline,budget,remark FROM v37_inquiry WHERE buyer='重庆理工大学'"):
    print(json.dumps(dict(r), ensure_ascii=False))

print("\n== tenders 表（is_test 标注）中含重庆理工/工商 ==")
for r in cur.execute("SELECT tender_id,title,buyer,source_url,publish_date,verify_status,is_test FROM tenders WHERE title LIKE '%复印纸%' OR buyer LIKE '%重庆%'"):
    print(json.dumps(dict(r), ensure_ascii=False))

print("\n== data/*.json 中 URL 出现计数 ==")
for p in sorted(glob.glob(os.path.join(ZT, "data", "*.json"))):
    txt = open(p, encoding="utf-8", errors="ignore").read()
    n_lig = txt.count(URL_LIG)
    n_gs = txt.count(URL_GS)
    if n_lig or n_gs:
        print(os.path.basename(p), "理工URL=", n_lig, "工商URL=", n_gs)

con.close()
