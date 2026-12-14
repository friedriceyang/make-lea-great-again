# -*- coding: utf-8 -*-
"""回读幻灯片，核对页序、标题与 77 户编码覆盖。"""
import json, re, sys

raw = open("deck.xml", encoding="utf-8").read()
# 兼容两种返回：纯 XML 或 JSON 包裹
if raw.lstrip().startswith("{"):
    obj = json.loads(raw)
    raw = json.dumps(obj, ensure_ascii=False)
    m = re.search(r'"xml"\s*:\s*"((?:[^"\\]|\\.)*)"', raw)
    if m:
        raw = json.loads('"' + m.group(1) + '"')
slides = re.findall(r"<slide\b.*?</slide>", raw, re.S)
print("页数:", len(slides))
for i, s in enumerate(slides, 1):
    texts = re.findall(r"<p>(.*?)</p>", s, re.S)
    first = re.sub(r"<[^>]+>", "", texts[0]) if texts else ""
    title = re.sub(r"<[^>]+>", "", texts[1]) if len(texts) > 1 else ""
    codes = re.findall(r"B\d{4}-[A-Z0-9]{6}", s)
    print(f"{i:02d} | {first[:40]} | {title[:44]} | 编码{len(set(codes))}")
allc = set()
for s in slides:
    allc |= set(re.findall(r"B\d{4}-[A-Z0-9]{6}", s))
print("去重客户编码数:", len(allc))
