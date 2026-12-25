# -*- coding: utf-8 -*-
import json
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/"
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe"
SHOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261225\accept_daily_20261225.png"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = b.new_page(viewport={"width": 1600, "height": 1100})
    pg.goto(URL, wait_until="networkidle", timeout=60000)
    pg.wait_for_selector(".dp-title", timeout=20000)
    title = pg.inner_text(".dp-title")
    wrap = pg.inner_text(".dp-wrap")
    btn = pg.inner_text(".dp-open")
    pg.click(".dp-open")
    pg.wait_for_selector("#newsMdl.open", timeout=10000)
    modal_title = pg.inner_text("#nT")
    modal_sub = pg.inner_text("#nS")
    info = pg.evaluate("""() => {
        const b = document.querySelector('#nB');
        const hs = [...b.querySelectorAll('h2,h3,h4')];
        const h = hs.find(x => x.textContent.includes('检验题'));
        let ol = h ? h.nextElementSibling : null;
        while (ol && ol.tagName !== 'OL') ol = ol.nextElementSibling;
        const refs = [...b.querySelectorAll('.rul a')].map(a => a.href);
        return {
            question_heading: h ? h.textContent.trim() : null,
            question_count: ol ? ol.querySelectorAll('li').length : 0,
            questions: ol ? [...ol.querySelectorAll('li')].map(li => li.textContent.trim()) : [],
            refs_count: refs.length,
            refs: refs,
            body_len: (b.innerText || '').length
        };
    }""")
    pg.screenshot(path=SHOT, full_page=False)
    out = {
        "url": URL,
        "title": title,
        "button": btn,
        "wrap_excerpt": wrap[:400],
        "modal_title": modal_title,
        "modal_sub": modal_sub,
        **info,
        "screenshot": SHOT,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    b.close()