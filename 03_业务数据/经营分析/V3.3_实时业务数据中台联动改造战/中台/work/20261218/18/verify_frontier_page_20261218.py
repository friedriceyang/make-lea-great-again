# -*- coding: utf-8 -*-
"""2026-12-18 18:00 前沿资讯上屏实读验收。"""
import datetime
import json
import os
import re
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261218", "18")
URL = "http://127.0.0.1:8899/"
frontier = json.load(open(os.path.join(ZT, "nightcity", "data", "frontier.json"), encoding="utf-8"))
latest = frontier[0]
expected_titles = [
    "2026年贺岁档总票房突破11亿元",
    "九部门发布人形机器人产业标准体系建设指南",
    "燃！直击冬季练兵比武现场",
    "B站基于华为昇腾NPU完成IndexTTS 2.5语音模型原生训练",
    "Thinking Machines开放实时交互模型Inkling Interaction有限预览",
]
res = {"url": URL, "frontier_count": len(frontier), "latest": latest.get("title"),
       "latest_time": latest.get("time"), "checks": {}, "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1680, "height": 1050})
    resp = pg.goto(URL, wait_until="load", timeout=60000)
    res["http_status"] = resp.status if resp else None
    pg.wait_for_timeout(3500)
    text = pg.inner_text("body")
    flat = text.replace(" ", "")
    res["text_len"] = len(text)
    res["checks"]["HTTP 200"] = res["http_status"] == 200
    res["checks"]["页面显示前沿资讯模块"] = "前沿资讯" in text
    res["checks"]["frontier.json 条数=115"] = len(frontier) == 115
    res["checks"]["最新条=贺岁档11亿 / 17:38"] = (
        latest.get("title") == expected_titles[0] and latest.get("time") == "2026-12-18 17:38")
    for t in expected_titles:
        res["checks"]["页面可见最新条：" + t[:18]] = t in text
    res["checks"]["页面已不含旧最新 12-15 MiniMax"] = "MiniMax M4" not in text[:2000]
    pg.screenshot(path=os.path.join(OUT, "accept_frontier_20261218.png"), full_page=False)
    b.close()
res["visible_frontier_sections"] = re.findall(r"(2026年贺岁档总票房突破11亿元|九部门发布人形机器人产业标准体系建设指南|燃！直击冬季练兵比武现场|B站基于华为昇腾)", text)
json.dump(res, open(os.path.join(OUT, "accept_frontier_20261218.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
if not all(res["checks"].values()):
    raise SystemExit(2)