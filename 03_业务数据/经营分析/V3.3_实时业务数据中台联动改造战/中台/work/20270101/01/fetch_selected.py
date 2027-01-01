# -*- coding: utf-8 -*-
import json, os, re, sys, time, urllib.request
from html import unescape

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
W = os.path.join(M, "work", "20270101", "01")
DOC = os.path.join(W, "candidates_all_new.json")
OUT = os.path.join(W, "selected_pages")
os.makedirs(OUT, exist_ok=True)
items = json.load(open(DOC, encoding="utf-8"))["items"]
sel = [14,16,24,27,28,31,33,41,45,47,55,68,71,72,74,78,80,84,86,87,88,89,90,91,92,94,95,96,99,100,103,108,110,113,117,119,120,122,123,124,127,128,130,131,134,135,136]
seen = set(); chosen = []
for n in sel:
    x = dict(items[n-1]); x["cand_no"] = n
    if x["url"] in seen: continue
    seen.add(x["url"]); chosen.append(x)
json.dump(chosen, open(os.path.join(W, "selected_candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("selected", len(chosen))
HEAD = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36","Referer":"http://www.ccgp.gov.cn/"}

def get_text(url):
    req = urllib.request.Request(url, headers=HEAD)
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read()
        ctype = r.headers.get_content_charset() or ""
    head = raw[:3000].decode("ascii", errors="ignore")
    m = re.search(r'charset=["\']?([\w-]+)', head, re.I)
    enc = (m.group(1) if m else ctype) or "utf-8"
    if enc.lower() in ("gb2312","gbk"): enc = "gb18030"
    html = raw.decode(enc, errors="ignore")
    html = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<noscript[\s\S]*?</noscript>", "\n", html, flags=re.I)
    html = re.sub(r"<br\s*/?>|</p>|</div>|</tr>|</li>|</h\d>", "\n", html, flags=re.I)
    text = re.sub(r"<[^>]+>", "", html)
    text = unescape(text)
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines()]
    lines = [x for x in lines if x]
    return "\n".join(lines)

for i, x in enumerate(chosen, 1):
    fn = os.path.join(OUT, f"{i:02d}_{x['cand_no']:03d}.txt")
    if os.path.exists(fn) and os.path.getsize(fn) > 200 and "ERROR" not in open(fn, encoding="utf-8").read()[:100]:
        print(i, "cached", x["cand_no"]); continue
    try:
        text = get_text(x["url"])
        open(fn, "w", encoding="utf-8").write(f"URL: {x['url']}\nTITLE: {x['title']}\nFETCHED: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n{text}")
        print(i, x["cand_no"], len(text), x["title"][:45])
    except Exception as e:
        print(i, x["cand_no"], "ERROR", repr(e))
        open(fn, "w", encoding="utf-8").write(f"URL: {x['url']}\nERROR: {repr(e)}\n")
    time.sleep(0.2)
