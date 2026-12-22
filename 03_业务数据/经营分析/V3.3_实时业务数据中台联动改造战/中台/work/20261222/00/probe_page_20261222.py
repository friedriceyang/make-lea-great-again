# -*- coding: utf-8 -*-
import json, os
from playwright.sync_api import sync_playwright
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261222", "00")
URL = "http://127.0.0.1:8899/"
EXE = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1259\chrome-win64\chrome.exe"
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EXE)
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(2500)
    res["title"] = pg.title()
    home_text = pg.inner_text("body")
    res["home_head"] = home_text[:800]
    data = pg.evaluate("() => JSON.parse(document.getElementById('ncD').textContent)")
    res["caliber"] = data.get("inq_caliber", {})
    res["feed_count"] = len(data.get("feed", []))
    res["feed_1222"] = [x for x in data.get("feed", []) if str(x.get("id", "")).startswith("WEB-20261222") or str(x.get("key", "")).startswith("WEB-20261222")]
    res["feed_sample"] = data.get("feed", [])[-3:]
    res["groups"] = [{"name": g.get("name"), "state": g.get("state"), "items": len(g.get("items", []))} for g in data.get("inq_match_groups", [])]
    pg.get_by_role("button", name="04商机视图").click()
    pg.wait_for_timeout(2500)
    res["opp_text"] = pg.inner_text("body")[:2500]
    pg.screenshot(path=os.path.join(OUT, "probe_opp.png"), full_page=False)
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=2)[:12000])
json.dump(res, open(os.path.join(OUT, "probe_page_20261222.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)