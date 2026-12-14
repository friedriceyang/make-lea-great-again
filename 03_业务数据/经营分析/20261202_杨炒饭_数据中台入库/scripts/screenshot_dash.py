# -*- coding: utf-8 -*-
"""打开本地中台看板，切到「财年画像」视图，截取 12 月新增数据可见的 PNG 证据。"""
import sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8899/"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\中台看板验证_20261202.png"

with sync_playwright() as p:
    browser = None
    for channel, kw in [("chrome", {}), ("msedge", {})]:
        try:
            browser = p.chromium.launch(channel=channel, headless=True, args=["--no-sandbox"])
            print("启动浏览器:", channel)
            break
        except Exception as e:
            print(channel, "启动失败:", repr(e)[:160])
    if browser is None:
        browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=1)
    page.goto(URL, wait_until="networkidle", timeout=15000)
    time.sleep(1.5)
    # 切到财年画像（v37_summary 月度业绩在这里展示）
    page.evaluate("setTab('财年画像')")
    time.sleep(1.8)
    # 取页面文本里 2026-12 行，留证
    body_text = page.inner_text("#view")
    dec_line = [ln for ln in body_text.splitlines() if "2026-12" in ln]
    print("页面 2026-12 行:", dec_line)
    page.screenshot(path=OUT, full_page=True)
    print("截图:", OUT, os.path.getsize(OUT), "bytes")
    browser.close()
