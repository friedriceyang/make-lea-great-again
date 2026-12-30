# -*- coding: utf-8 -*-
import re
p = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\reports\日报_20261230.html"
s = open(p, encoding="utf-8").read()
print("len", len(s))
print("has ** :", "**" in s, "| has |--- :", "|---" in s, "| has backtick:", "`" in s)
m = re.search(r"<title>(.*?)</title>", s)
print("title:", m.group(1) if m else None)
bad = 0
for tag in ["table", "tr", "td", "th", "h1", "h2", "h3", "div", "p", "ul", "li", "blockquote", "strong"]:
    o = len(re.findall(r"<%s[\s>]" % tag, s)); c = len(re.findall(r"</%s>" % tag, s))
    ok = (o == c)
    bad += 0 if ok else 1
    print(f"{tag}: open={o} close={c} {'OK' if ok else 'MISMATCH'}")
pipe = [i for i, l in enumerate(s.splitlines(), 1) if re.search(r">\s*\|.*\|\s*<", l)]
print("pipe-lines:", pipe[:5], "count", len(pipe))
for k in ["3,258,074.11", "BF-05-20261230-1713", "1552.02", "325.81", "杨帆", "各 Agent 当日工作明细", "2026-12-30 17:13"]:
    print(k, k in s)
print("VERDICT", "PASS" if (bad == 0 and "**" not in s and "|---" not in s and not pipe) else "FAIL")
