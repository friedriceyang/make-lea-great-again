# -*- coding: utf-8 -*-
"""2026-12-30 17点 G采通双源订单只读拉取（JW军网 + JD京东），覆盖完整分页。"""
import importlib.util, json, os, sys, time
from datetime import datetime, timedelta, timezone
WORK = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261230\17"
PKG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\scripts\pull_orders_cookie.py"
CFG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\g3-sale-order-export\config\account.json"
OUT = os.path.join(WORK, "g3_orders_pull_20261230_17.json")
BJT = timezone(timedelta(hours=8))
START, END = "2026-12-01", "2026-12-30"
os.makedirs(WORK, exist_ok=True)
spec = importlib.util.spec_from_file_location("pull_orders_cookie", PKG)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def main():
    client = mod.G3OrderClient(CFG, salesperson_id=110, page_size=100)
    client.login()
    print("login ok", flush=True)
    # 走新版 _paginate（自动半页补齐 + 整页重复检测 + 覆盖断言）
    try:
        jw_total, jw_scanned, jw_rows = client._paginate(client._jw_page)
        print("JW ok total", jw_total, "scanned", jw_scanned, flush=True)
    except Exception as e:
        print("JW paginate error", type(e).__name__, e, flush=True); raise
    jd_total, jd_scanned, jd_rows = None, 0, []
    try:
        jd_total, jd_scanned, jd_rows = client._paginate(client._jd_page)
        print("JD ok total", jd_total, "scanned", jd_scanned, flush=True)
    except Exception as e:
        print("JD paginate error", type(e).__name__, e, flush=True)
        # 回退：按昨日方式逐页拉，空页/短页用 pageSize=50 子页补
        jd_pages, subfill = {}, []
        client.page_size = 100
        total = None
        for pg in range(1, 80):
            t, rows = None, None
            for attempt in range(3):
                try:
                    t, rows = client._jd_page(pg)
                    break
                except Exception as ee:
                    print("JD retry", pg, type(ee).__name__, flush=True); time.sleep(1.5)
            if t: total = t
            if rows:
                jd_pages[pg] = rows
            else:
                client.page_size = 50
                sub = []
                for spg in (2*pg-1, 2*pg):
                    if total and (spg-1)*50 >= total: break
                    try:
                        _, srows = client._jd_page(spg)
                    except Exception:
                        srows = []
                    if srows: sub.extend(srows)
                client.page_size = 100
                if sub:
                    jd_pages[pg] = sub; subfill.append({"page": pg, "sub_rows": len(sub)})
                else:
                    print("JD empty page", pg, flush=True)
            if total and sum(len(v) for v in jd_pages.values()) >= total:
                break
            time.sleep(0.12)
        jd_rows = []
        for pg in sorted(jd_pages): jd_rows.extend(jd_pages[pg])
        jd_total, jd_scanned = total, len(jd_rows)
        print("JD fallback total", total, "scanned", jd_scanned, "subfill", subfill, flush=True)

    jw_orders, jd_orders = [], []
    for r in jw_rows:
        d = (r.get("orderTime") or "")[:10]
        if START <= d <= END:
            jw_orders.append(client._norm_jw(r))
    for r in jd_rows:
        dt = client._jd_bjt(r)
        d = dt.strftime("%Y-%m-%d") if dt else ""
        if START <= d <= END:
            jd_orders.append(client._norm_jd(r))
    result = {
        "pulled_at": datetime.now(BJT).strftime("%Y-%m-%d %H:%M:%S"),
        "salespersonId": 110, "range": [START, END],
        "jw_total_scanned": jw_scanned, "jd_total_scanned": jd_scanned,
        "jw_api_total": jw_total, "jd_api_total": jd_total,
        "jw_orders": jw_orders, "jd_orders": jd_orders,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: result[k] for k in ("pulled_at","range","jw_api_total","jd_api_total","jw_total_scanned","jd_total_scanned")} | {"jw_matched":len(jw_orders),"jd_matched":len(jd_orders),"out":OUT}, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__":
    main()
