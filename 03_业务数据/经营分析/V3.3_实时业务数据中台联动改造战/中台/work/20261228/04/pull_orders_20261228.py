# -*- coding: utf-8 -*-
"""2026-12-25 G采通双源订单只读拉取（JW军网 + JD京东）"""
import importlib.util
import json
import os

WORK = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261228\17"
PKG = r"D:\makeleagreatagain\skills\炒炒军团岗位职责技能包_v2.11.0_20261224\scripts\pull_orders_cookie.py"
CFG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\g3-sale-order-export\config\account.json"
OUT = os.path.join(WORK, "g3_orders_pull_20261228.json")
os.makedirs(WORK, exist_ok=True)

spec = importlib.util.spec_from_file_location("pull_orders_cookie", PKG)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

client = mod.G3OrderClient(CFG, salesperson_id=110, page_size=100)
client.login()
result = client.pull("2026-12-26", "2026-12-28")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

summary = {
    "pulled_at": result["pulled_at"],
    "salespersonId": result["salespersonId"],
    "range": result["range"],
    "jw_api_total": result["jw_api_total"],
    "jd_api_total": result["jd_api_total"],
    "jw_scanned": result["jw_total_scanned"],
    "jd_scanned": result["jd_total_scanned"],
    "jw_matched": len(result["jw_orders"]),
    "jd_matched": len(result["jd_orders"]),
    "out": OUT,
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
