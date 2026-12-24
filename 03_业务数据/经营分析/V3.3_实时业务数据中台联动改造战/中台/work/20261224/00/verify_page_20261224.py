# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-24 晨扫浏览器实读商机视图（真浏览器，不靠 HTTP 200）"""
import json, os, re
from playwright.sync_api import sync_playwright

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261224", "00")
URL = "http://127.0.0.1:8899/"
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe"
ledger = json.load(open(os.path.join(ZT, "data", "public_bid_ledger_20261224.json"), encoding="utf-8"))
collect = json.load(open(os.path.join(ZT, "data", "inquiry_collect_20261224.json"), encoding="utf-8"))
snap = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
gen_at = snap["meta"]["generated_at"]

res = {"url": URL, "expected": {
    "version": "V3.4-2026-12-24", "chip": "SNAPSHOT " + gen_at[:16],
    "public": "277条", "caliber": "库内 170 + 联网核验 107", "matched": "5条 · 5 户",
    "levels": "M1 0 · M2 5", "leads": "62条", "foot": "联网核验 107（过期 44）",
}, "checks": {}}
errors, page_errors = [], []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: page_errors.append(str(e)))
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(2600)
    res["title"] = pg.title()
    text0 = pg.inner_text("body")
    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["版本 V3.4-2026-12-24"] = res["expected"]["version"] in text0
    res["checks"]["快照 chip 与 snapshot 一致"] = res["expected"]["chip"] in text0
    pg.screenshot(path=os.path.join(OUT, "accept_home_20261224.png"), full_page=False)

    pg.click('.tab[data-k="opp"]')
    pg.wait_for_timeout(1000)
    text = pg.inner_text("#view")
    res["opp_text_len"] = len(text)
    res["checks"]["商机标签已激活"] = pg.evaluate("!!document.querySelector('.tab[data-k=\"opp\"].on')")
    res["checks"]["公开标讯 277条"] = "277条" in text
    res["checks"]["口径 库内170 + 联网核验107"] = "库内 170 + 联网核验 107" in text
    res["checks"]["已匹配 5条·5户"] = ("5条 · 5 户" in text) or ("5条 · 5 户" in text.replace(" ", ""))
    res["checks"]["等级 M1 0 · M2 5"] = ("M1 0 · M2 5" in text) or ("M10·M25" in text.replace(" ", ""))
    res["checks"]["线索 62条（线索层10不计商机）"] = ("62条" in text and "线索层 10 条不计入" in text)
    res["checks"]["底部口径含联网核验107/过期44"] = "联网核验 107（过期 44）" in text
    res["checks"]["数据版本与快照一致"] = ("SNAPSHOT " + gen_at[:16]) in pg.inner_text("body")

    # 最新匹配池 Top12：解析表行，核对在期新增公告的截止/预算
    top_rows = pg.eval_on_selector_all("#view table", """els => {
        const t = els.find(e => e.tHead && e.tHead.innerText.includes('剩余'));
        return t ? [...t.tBodies[0].rows].map(r => [...r.cells].map(c => c.innerText.trim())) : [];
    }""")
    res["top12_count"] = len(top_rows)
    res["top12_first3"] = top_rows[:3]
    new_by_name = {x["name"]: x for x in ledger["new_verified"]}
    checks_visible = []
    for key in ("鄂州市公共资源交易中心", "昆山市教育局", "新余市老干部中心"):
        hit = next((r for r in top_rows if key in r[0]), None)
        checks_visible.append(hit is not None)
    res["checks"]["最新匹配池 Top12 含3条当日新增"] = all(checks_visible)
    # 具体数值与台账一致
    def row_of(sub):
        return next((r for r in top_rows if sub in r[0]), None)
    ez = row_of("鄂州市公共资源交易中心")
    ks = row_of("昆山市教育局")
    xy = row_of("新余市老干部中心")
    res["checks"]["鄂州家具框架：预算0/剩余372天"] = bool(ez and ez[2] == "0" and ez[3].startswith("372"))
    res["checks"]["昆山娄苑路：预算6,972,991/剩余22天"] = bool(ks and ks[2] == "6,972,991" and ks[3].startswith("22"))
    res["checks"]["新余LED：预算560,000/剩余21天"] = bool(xy and xy[2] == "560,000" and xy[3].startswith("21"))
    # 过期条不进入最新匹配池/客户分组
    res["checks"]["新过期贵州理工不出现"] = "贵州理工学院" not in text
    res["checks"]["新过期荆州开发区高中不出现"] = "荆州开发区高级中学" not in text

    # 客户分组 5 条：核对户名与截止
    for cust, dl in [
        ("沧州博畅商贸有限公司", "2027-01-13 09:00"),
        ("哈尔滨合智创达科技发展有限公司", "2026-12-25 09:00"),
        ("领先时代(天津)科技有限公司", "2027-01-12 08:30"),
        ("武汉步步通商贸", "2026-12-29 14:00"),
        ("广州铭轩文化科技有限公司", "2026-12-25 17:00"),
    ]:
        ok = (cust in text) and (dl in text)
        res["checks"]["客户分组 %s 截止 %s" % (cust[:8], dl)] = ok
    res["checks"]["客户分组无北京铭邦（已滚动过期剔除）"] = "北京铭邦" not in text

    res["checks"]["无 console error"] = len(errors) == 0
    res["checks"]["无 pageerror"] = len(page_errors) == 0
    res["checks"]["1680 无横向滚动"] = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    pg.screenshot(path=os.path.join(OUT, "accept_opp_20261224.png"), full_page=True)

    # 390 窄屏
    pg2 = b.new_page(viewport={"width": 390, "height": 844})
    err2 = []
    pg2.on("pageerror", lambda e: err2.append(str(e)))
    pg2.goto(URL, wait_until="load", timeout=60000)
    pg2.wait_for_timeout(1800)
    pg2.click('.tab[data-k="opp"]')
    pg2.wait_for_timeout(700)
    res["mobile390_scrollWidth"] = pg2.evaluate("document.documentElement.scrollWidth")
    res["checks"]["390 无横向滚动"] = res["mobile390_scrollWidth"] <= 391
    res["checks"]["390 无 pageerror"] = len(err2) == 0
    pg2.screenshot(path=os.path.join(OUT, "accept_opp_390_20261224.png"), full_page=False)
    b.close()

res["console_errors"] = errors
res["page_errors"] = page_errors
res["passed"] = all(res["checks"].values())
res["failed_checks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "accept_page_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("http_status", "title", "top12_count", "top12_first3", "passed", "failed_checks", "checks")}, ensure_ascii=False, indent=1))
if not res["passed"]:
    raise SystemExit(2)