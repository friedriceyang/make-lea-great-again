#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""商机页分组面板专项校验：KPI 实读数、7 组 8 条、390 窄屏无横滚、截图落 verify/"""
import io, sys, os, json
from playwright.sync_api import sync_playwright

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
URL = "http://127.0.0.1:8899/nightcity/dist/index.html"
SHOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity\verify"
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1255\chrome-win64\chrome.exe"
os.makedirs(SHOT, exist_ok=True)

checks = {}
with sync_playwright() as p:
    br = p.chromium.launch(headless=True, executable_path=CHROME)

    # ---- 桌面 1440 ----
    pg = br.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_timeout(500)
    pg.click('.tab[data-k="opp"]')
    pg.wait_for_timeout(400)

    rep = pg.evaluate("""()=>{
      const ks=[...document.querySelectorAll('#view .k')].map(k=>({
        l:k.querySelector('.l').textContent.trim(),
        v:k.querySelector('.v').textContent.trim(),
        s:k.querySelector('.s').textContent.trim()
      }));
      const groups=[...document.querySelectorAll('#view .mgroup')].map(g=>({
        head:g.querySelector('.mg-head').textContent.trim(),
        rows:g.querySelectorAll('tbody tr').length
      }));
      const ev=[...document.querySelectorAll('#view .mgroup .tag')].map(t=>t.textContent.trim());
      const sw=document.documentElement.scrollWidth, iw=window.innerWidth;
      const bodyTxt=document.getElementById('view').innerText;
      return {ks,groups,ev,sw,iw,hscroll:sw>iw,
        hasEmptyNote:bodyTxt.includes('89 户无匹配证据'),
        hasNoContact:/1[3-9]\\d{9}/.test(bodyTxt)};
    }""")
    checks["desktop"] = rep
    checks["desktop"]["pageerrors"] = errs
    pg.screenshot(path=os.path.join(SHOT, "opp_groups.png"), full_page=True)

    # ---- 窄屏 390 ----
    pg2 = br2 = None
    br2 = p.chromium.launch(headless=True, executable_path=CHROME)
    pg2 = br2.new_page(viewport={"width": 390, "height": 844})
    errs2 = []
    pg2.on("pageerror", lambda e: errs2.append(str(e)))
    pg2.goto(URL, wait_until="networkidle")
    pg2.wait_for_timeout(500)
    pg2.click('.tab[data-k="opp"]')
    pg2.wait_for_timeout(400)
    rep2 = pg2.evaluate("""()=>{
      const sw=document.documentElement.scrollWidth, iw=window.innerWidth;
      return {sw,iw,hscroll:sw>iw,
        groups:document.querySelectorAll('#view .mgroup').length,
        rows:document.querySelectorAll('#view .mgroup tbody tr').length};
    }""")
    rep2["pageerrors"] = errs2
    checks["mobile390"] = rep2
    pg2.screenshot(path=os.path.join(SHOT, "opp_groups_mobile.png"), full_page=True)

    br.close(); br2.close()

print(json.dumps(checks, ensure_ascii=False, indent=1))

# 台账口径断言
c = checks["desktop"]
assert c["groups"].__len__() == 7, "分组数应为 7"
assert sum(g["rows"] for g in c["groups"]) == 8, "分组标讯应为 8 条"
assert c["hscroll"] is False, "桌面横滚"
assert checks["mobile390"]["hscroll"] is False, "窄屏横滚"
assert c["pageerrors"] == [] and checks["mobile390"]["pageerrors"] == []
print("\nPASS: 7 组 / 8 条 / 双宽度无横滚 / 无 pageerror")
