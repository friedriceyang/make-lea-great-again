# -*- coding: utf-8 -*-
"""04/05 复核 2026-12-21 新增 JW 空 sales 姓名字段的原始接口归属字段（只读）。"""
import importlib.util
import json
import os

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W17 = os.path.join(ZT, "work", "20261221", "17")
AN = os.path.join(W17, "analyze_pull_20261221.json")
PKG = r"D:\makeleagreatagain\skills\炒炒军团岗位职责技能包_v2.8.0_20261215\scripts\pull_orders_cookie.py"
CFG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\g3-sale-order-export\config\account.json"
OUT = os.path.join(W17, "jw_sales_evidence_20261221.json")

a = json.load(open(AN, encoding="utf-8"))
codes = [x["order_code"] for x in a["new_jw_sales_null"]]

spec = importlib.util.spec_from_file_location("pull_orders_cookie", PKG)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
client = mod.G3OrderClient(CFG, salesperson_id=110, page_size=100)
client.login()

rows = []
for code in codes:
    path = ("/apinew/manage/order/pageList?pageNum=1&pageSize=20&salespersonId=110"
            "&targetOrderCode=" + code)
    _, body = client._request(path, "GET")
    j = json.loads(body.decode("utf-8", "replace"))
    items = (j.get("result") or {}).get("list") or []
    for r in items:
        rows.append({
            "order_code": code,
            "id": r.get("id"),
            "orderTime": r.get("orderTime"),
            "orderPrice": r.get("orderPrice"),
            "projectName": r.get("projectName"),
            "salesperson": r.get("salesperson"),
            "salespersonId": r.get("salespersonId"),
            "targetPlatformName": r.get("targetPlatformName"),
            "sourceType": r.get("sourceType"),
            "state": r.get("state"),
        })

out = {
    "checked_at": __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "salesperson_query_id": 110,
    "note": "JW 新增订单 salesperson 姓名为空，但原始接口 salespersonId=110（杨帆）；不按项目名推定，按字段级 ID 留证。",
    "count": len(rows),
    "all_salesperson_id_110": all(r.get("salespersonId") == 110 for r in rows),
    "rows": rows,
}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=2))