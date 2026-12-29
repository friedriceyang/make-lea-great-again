# -*- coding: utf-8 -*-
"""2026-12-29 17点 G采通双源订单只读拉取（JW军网 + JD京东完整分页补齐）
JD 分页修复：遇空页不直接停止，尝试 pageSize=50 补齐该 offset；继续翻到 ceil(total/100) 页。
"""
import importlib.util, json, os, math, time
from datetime import datetime, timedelta, timezone
WORK = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261229\17"
PKG = r"D:\makeleagreatagain\skills\炒炒军团岗位职责技能包_v2.11.0_20261224\scripts\pull_orders_cookie.py"
CFG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\g3-sale-order-export\config\account.json"
OUT = os.path.join(WORK, "g3_orders_pull_20261229_17.json")
BJT = timezone(timedelta(hours=8))
START, END = "2026-12-01", "2026-12-29"
os.makedirs(WORK, exist_ok=True)
spec = importlib.util.spec_from_file_location("pull_orders_cookie", PKG)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
client = mod.G3OrderClient(CFG, salesperson_id=110, page_size=100)
client.login()

jw_total, jw_scanned, jw_rows = client._paginate(client._jw_page)
# JD 自定义分页：不因单个空页/短页停止
client.page_size = 100
jd_pages = {}
jd_total = 0
jd_scanned_raw = 0
jd_subfill = []
max_pages = 60
for pg in range(1, max_pages + 1):
    try:
        t, rows = client._jd_page(pg)
    except Exception as e:
        print("JD page error", pg, type(e).__name__, str(e)[:80], flush=True)
        time.sleep(1.0)
        t, rows = client._jd_page(pg)
    if t:
        jd_total = t
    if rows:
        jd_pages[pg] = rows
        jd_scanned_raw += len(rows)
    else:
        # 尝试 pageSize=50 对应 offset 的两页补齐
        client.page_size = 50
        sub_rows = []
        for spg in (2 * pg - 1, 2 * pg):
            try:
                _, srows = client._jd_page(spg)
            except Exception:
                srows = []
            if srows:
                sub_rows.extend(srows)
        client.page_size = 100
        if sub_rows:
            jd_pages[pg] = sub_rows
            jd_scanned_raw += len(sub_rows)
            jd_subfill.append({"page": pg, "sub_rows": len(sub_rows)})
        else:
            print("JD empty page", pg, flush=True)
    if jd_total and pg >= math.ceil(jd_total / 100) + 2:
        break
    time.sleep(0.15)
jd_rows = []
for pg in sorted(jd_pages):
    jd_rows.extend(jd_pages[pg])

def jd_bjt(record):
    raw = record.get("orderTime")
    if not raw:
        return None
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(BJT)

jw_orders, jd_orders = [], []
for r in jw_rows:
    d = (r.get("orderTime") or "")[:10]
    if START <= d <= END:
        jw_orders.append(client._norm_jw(r))
for r in jd_rows:
    dt = jd_bjt(r)
    d = dt.strftime("%Y-%m-%d") if dt else ""
    if START <= d <= END:
        jd_orders.append(client._norm_jd(r))

result = {
    "pulled_at": datetime.now(BJT).strftime("%Y-%m-%d %H:%M:%S"),
    "salespersonId": 110,
    "range": [START, END],
    "jw_total_scanned": jw_scanned,
    "jd_total_scanned": jd_scanned_raw,
    "jw_api_total": jw_total,
    "jd_api_total": jd_total,
    "jw_pages": None,
    "jd_pages_fetched": sorted(jd_pages),
    "jd_subfill": jd_subfill,
    "jw_orders": jw_orders,
    "jd_orders": jd_orders,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
summary = {
    "pulled_at": result["pulled_at"], "jw_api_total": jw_total, "jd_api_total": jd_total,
    "jw_scanned": jw_scanned, "jd_scanned": jd_scanned_raw,
    "jw_matched": len(jw_orders), "jd_matched": len(jd_orders),
    "jd_pages_fetched": len(jd_pages), "jd_subfill": jd_subfill,
    "out": OUT,
}
print(json.dumps(summary, ensure_ascii=False, indent=2))