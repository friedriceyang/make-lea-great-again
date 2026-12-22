# -*- coding: utf-8 -*-
import re, json, urllib.request, os
TARGETS = [
    ("p19_人行福建一体机", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261217_27896370.htm"),
    ("p20_吉林大学打印设备", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261217_27896346.htm"),
    ("p21_外交部打印设备B", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261221_27919755.htm"),
]
base = os.path.dirname(os.path.abspath(__file__)) + r"\pages"
idx = json.load(open(os.path.join(base, "fetch_index.json"), encoding="utf-8"))
for name, url in TARGETS:
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
    m = re.search(r"发布时间[：:]\s*([0-9]{4}年[0-9]{1,2}月[0-9]{1,2}日[^<]{0,20})", html)
    pub = m.group(1).strip() if m else ""
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", "\n", txt)
    lines = [x.strip() for x in txt.splitlines() if x.strip()]
    out = os.path.join(base, name + ".txt")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    idx.setdefault("pages", []).append({"page": name, "url": url, "pub_raw": pub, "file": name + ".txt"})
    print(name, pub, len(lines))
json.dump(idx, open(os.path.join(base, "fetch_index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)