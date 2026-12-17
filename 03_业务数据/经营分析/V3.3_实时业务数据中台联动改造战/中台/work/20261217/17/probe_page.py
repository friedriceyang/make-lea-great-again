# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    r = pg.goto("http://127.0.0.1:8899/", wait_until="load", timeout=60000)
    pg.wait_for_timeout(3000)
    print("status", r.status if r else None)
    print("title", pg.title())
    t = pg.inner_text("body")
    print("len", len(t))
    print(t[:2500])
    b.close()