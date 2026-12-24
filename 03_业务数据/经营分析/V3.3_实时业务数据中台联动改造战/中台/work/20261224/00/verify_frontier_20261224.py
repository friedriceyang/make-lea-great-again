# -*- coding: utf-8 -*-
"""00杨炒饭 · 2026-12-24 前沿资讯补屏后无头浏览器实读验收（Chromium --dump-dom）"""
import json, os, re, subprocess, tempfile, urllib.request

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
OUT = os.path.join(ZT, "work", "20261224", "00")
URL = "http://127.0.0.1:8899/"
CHROME = r"C:\Users\LEA\AppData\Local\ms-playwright\chromium-1260\chrome-win64\chrome.exe"
TITLE = "《广州市人工智能发展促进条例》明年起施行 广州2030年智能算力规模将达70万—100万P"
frontier = json.load(open(os.path.join(ZT, "nightcity", "data", "frontier.json"), encoding="utf-8"))


def page_frontier_items(h):
    i = h.find('"frontier":[')
    if i < 0:
        i = h.find("frontier:[")
    if i < 0:
        return None
    j = h.find("[", i)
    depth = 0
    for k in range(j, len(h)):
        if h[k] == "[":
            depth += 1
        elif h[k] == "]":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(h[j:k + 1])
                except Exception:
                    return None
    return None


def strip_scripts(h):
    return re.sub(r"<script\b.*?</script>", "", h, flags=re.S | re.I)


def first_news(h_body):
    m = re.search(r'<div class="ni"[^>]*>.*?<div class="tt">(.*?)</div>.*?<div class="meta">(.*?)</div>', h_body, re.S)
    if not m:
        return None, None
    return re.sub(r"<[^>]+>", "", m.group(1)).strip(), re.sub(r"<[^>]+>", " | ", m.group(2)).strip()


prof = tempfile.mkdtemp(prefix="mlga_chrome_")
p = subprocess.run(
    [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--user-data-dir=" + prof,
     "--virtual-time-budget=7000", "--window-size=1680,1050", "--dump-dom", URL],
    capture_output=True, timeout=90,
)
raw = p.stdout.decode("utf-8", "ignore")
open(os.path.join(OUT, "frontier_rendered_dom.html"), "w", encoding="utf-8").write(raw)
body = strip_scripts(raw)
ni_count = len(re.findall(r'<div class="ni"', body))
first_title, first_meta = first_news(body)
embedded = page_frontier_items(raw)
with urllib.request.urlopen(URL, timeout=10) as r:
    http_status = r.status

res = {
    "url": URL,
    "http_status": http_status,
    "rendered_dom_bytes": len(p.stdout),
    "news_dom_count": ni_count,
    "first_title": first_title,
    "first_meta": first_meta,
    "embedded_count": len(embedded) if embedded is not None else None,
    "embedded_latest": embedded[0]["time"] if embedded else None,
    "source_count": len(frontier),
    "source_latest": frontier[0]["time"],
    "checks": {
        "HTTP 200": http_status == 200,
        "根首页存在可拖拽编辑按钮 #btnEdit": 'id="btnEdit"' in raw,
        "前沿资讯 DOM 条数 = 源 177 条": ni_count == len(frontier),
        "首条标题与最新源一致": first_title == TITLE,
        "首条分类 AI": bool(first_meta and "AI" in first_meta),
        "首条来源 新快报": bool(first_meta and "新快报" in first_meta),
        "首条时间 2026-12-24 08:45": bool(first_meta and "2026-12-24 08:45" in first_meta),
        "页面内嵌 frontier 177 条且最新=源": bool(embedded and len(embedded) == len(frontier) and embedded[0]["time"] == frontier[0]["time"] and embedded[0]["title"] == frontier[0]["title"]),
        "页面保留资讯详情弹窗与原文入口": ('id="newsMdl"' in raw and "function openNews" in raw and "打开原文" in raw),
    },
}
# 同步核对夜城成品 dist 的内嵌条数与最新条
dist = open(os.path.join(ZT, "nightcity", "dist", "index.html"), encoding="utf-8").read()
dist_items = page_frontier_items(dist)
res["dist_count"] = len(dist_items) if dist_items is not None else None
res["checks"]["夜城成品 dist 内嵌 177 条且最新=源"] = bool(
    dist_items and len(dist_items) == len(frontier) and dist_items[0]["time"] == frontier[0]["time"] and dist_items[0]["title"] == frontier[0]["title"]
)
res["passed"] = all(res["checks"].values())
res["failed_checks"] = [k for k, v in res["checks"].items() if not v]
json.dump(res, open(os.path.join(OUT, "accept_frontier_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=1))
if not res["passed"]:
    raise SystemExit(2)