# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    pg.goto("http://127.0.0.1:8899/", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    print("TITLE", pg.title())
    print("BODY0", pg.inner_text("body")[:1500])
    tabs = pg.eval_on_selector_all(".tab", "els=>els.map(e=>[e.dataset.k,e.innerText])")
    print("TABS", tabs)
    pg.click('.tab[data-k="opp"]')
    pg.wait_for_timeout(1200)
    print("OPP_TEXT", pg.inner_text("#view")[:5000])
    b.close()