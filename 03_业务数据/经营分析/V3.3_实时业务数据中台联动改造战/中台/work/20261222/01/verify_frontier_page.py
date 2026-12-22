# -*- coding: utf-8 -*-
"""HTTP 实读中台首页，核对前沿资讯条数与首条。只读。"""
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

URL = "http://127.0.0.1:8899/"
with urllib.request.urlopen(URL, timeout=10) as r:
    status = r.status
    html = r.read().decode("utf-8", "ignore")

marker = '"frontier":['
i = html.find(marker)
if i < 0:
    raise SystemExit("页面未找到 frontier 数据")
j = html.find("[", i)
depth = 0
for k in range(j, len(html)):
    if html[k] == "[":
        depth += 1
    elif html[k] == "]":
        depth -= 1
        if depth == 0:
            break
else:
    raise SystemExit("frontier 数组未闭合")
arr = json.loads(html[j:k + 1])
cats = {c: sum(1 for x in arr if x.get("cat") == c) for c in ("m", "pp", "c", "y", "o", "g")}
today = sum(1 for x in arr if str(x.get("time", "")).startswith("2026-12-22"))
out = {
    "url": URL,
    "http_status": status,
    "page_frontier_items": len(arr),
    "latest_time": arr[0]["time"] if arr else "",
    "latest_title": arr[0]["title"] if arr else "",
    "oldest_time": arr[-1]["time"] if arr else "",
    "today_items": today,
    "cat_counts": cats,
    "has_btnEdit": 'id="btnEdit"' in html,
    "has_v34_tag": "V3.4-2026-12-22" in html,
}
print(json.dumps(out, ensure_ascii=False, indent=2))