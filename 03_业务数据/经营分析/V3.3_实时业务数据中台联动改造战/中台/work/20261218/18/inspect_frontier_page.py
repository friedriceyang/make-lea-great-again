# -*- coding: utf-8 -*-
import re, sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
URL = 'http://127.0.0.1:8899/'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1680, 'height': 1050})
    resp = pg.goto(URL, wait_until='load', timeout=60000)
    print('status', resp.status if resp else None, 'title', pg.title())
    pg.wait_for_timeout(3000)
    print('--- nav/buttons ---')
    for sel in ['nav a', 'nav button', '.nav a', '.nav button', 'button', 'a']:
        els = pg.locator(sel)
        n = min(els.count(), 80)
        vals = []
        for i in range(n):
            try:
                t = els.nth(i).inner_text().strip()
                if t and len(t) < 40:
                    vals.append(t)
            except Exception:
                pass
        if vals:
            print(sel, vals[:40])
    text = pg.inner_text('body')
    print('--- body len', len(text), '---')
    for kw in ['前沿资讯', '资讯', '贺岁档', '两个中心', '人形机器人']:
        print(kw, kw in text)
    print('--- around 前沿 ---')
    for m in re.finditer('前沿', text):
        print(repr(text[max(0, m.start()-80):m.start()+180]))
        break
    print('--- hashes/links ---')
    for a in pg.locator('a').all()[:60]:
        print(a.get_attribute('href'), (a.inner_text() or '').strip()[:30])
    b.close()