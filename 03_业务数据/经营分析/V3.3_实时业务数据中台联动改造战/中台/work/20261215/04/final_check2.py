# -*- coding: utf-8 -*-
import json, os, sqlite3, subprocess
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
# 快照订单数
snap = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
print("snapshot meta:", snap.get("meta", {}))
for k in ["orders", "order_list", "v37_orders"]:
    if k in snap:
        v = snap[k]
        print("snapshot", k, type(v).__name__, len(v) if hasattr(v, "__len__") else v)
# 源文件大小
src = os.path.join(ZT, "work", "20261215", "04", "g3_orders_pull_20261215.json")
print("source size:", os.path.getsize(src))
# DB 复核
c = sqlite3.connect(os.path.join(ZT, "data", "ops.db"))
print("db orders:", c.execute("select count(*) from v37_orders").fetchone())
print("audit total:", c.execute("select count(*) from audit_log").fetchone())
c.close()
# git 状态（只读，不提交）
try:
    r = subprocess.run(["git", "-C", r"D:\makeleagreatagain", "status", "--porcelain"], capture_output=True, text=True, timeout=15)
    print("git rc:", r.returncode, "changes:", len([x for x in r.stdout.splitlines() if x.strip()]))
except Exception as e:
    print("git check:", type(e).__name__, e)
