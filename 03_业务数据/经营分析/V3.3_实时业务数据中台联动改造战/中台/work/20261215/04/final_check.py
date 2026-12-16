# -*- coding: utf-8 -*-
import sqlite3, os, json, datetime, hashlib
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
con = sqlite3.connect(DB)
cur = con.cursor()
print("count/sum/max:", cur.execute("select count(*),round(sum(amount),2),max(order_date) from v37_orders").fetchone())
print("by source:", cur.execute("select source,count(*),round(sum(amount),2) from v37_orders group by source").fetchall())
print("by date 12-12~14:", cur.execute("select order_date,count(*),round(sum(amount),2) from v37_orders where order_date>='2026-12-12' group by order_date").fetchall())
codes = ["20261212082217934001","20261212082139921001","20261213103537197001","20261213201908201001",
"20261214154345248001","20261214105254421001","20261214101658859001","1TY202411-CG86-11",
"TY202411-CG86-10","TY202411-CG86-9","352038807821","352380224019"]
missing = [c for c in codes if cur.execute("select 1 from v37_orders where order_code=?",(c,)).fetchone() is None]
print("missing codes:", missing)
print("audit BACKFILL:", cur.execute("select record_id,role,change_type from audit_log where change_type='BACKFILL' and table_name='v37_orders'").fetchall())
print("audit PUBLISH 04:", cur.execute("select record_id,role from audit_log where record_id like 'ROLE-04-20261215-1126%'").fetchall())
con.close()

files = [
    os.path.join(ZT, "data", "delivery_risk_20261215.json"),
    os.path.join(ZT, "work", "20261215", "04", "订单入库与取数固化_20261215.md"),
    os.path.join(ZT, "work", "20261215", "04", "insert_diff_20261215.json"),
    os.path.join(ZT, "work", "20261215", "04", "backup_manifest_20261215.json"),
    r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\scripts\pull_orders_cookie.py",
]
today = datetime.datetime.now().strftime("%Y%m%d")
for f in files:
    st = os.stat(f)
    mt = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y%m%d")
    print(os.path.basename(f), st.st_size, "mtime_today=", mt == today)

# 脚本内不得出现明文密码字段值；检查是否误写死凭据
script = r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\scripts\pull_orders_cookie.py"
src = open(script, encoding="utf-8").read()
for bad in ["password = \"", "password='", "token = \"", "110,"]:
    print("literal check", bad, bad in src)
cfg = json.load(open(r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\config\account.json", encoding="utf-8"))
print("config keys:", sorted(cfg.keys()))
