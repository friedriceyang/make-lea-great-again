# -*- coding: utf-8 -*-
"""用源表独立核对：幻灯片中 77 户编码与名称是否与 CSV 逐字一致。"""
import csv, re, json, glob, os

SRC = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\分析成果"
csv.field_size_limit(10**7)

rows = {}
with open(os.path.join(SRC, "精准销售策略库.csv"), encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        code = (r.get("客户编码") or "").strip()
        name = (r.get("客户名称") or "").strip()
        if code:
            rows[code] = name
print("源表客户数:", len(rows))

raw = open("deck.xml", encoding="utf-8").read()
if raw.lstrip().startswith("{"):
    obj = json.loads(raw)
    raw = obj.get("data", {}).get("xml") or json.dumps(obj, ensure_ascii=False)
slides = re.findall(r"<slide\b.*?</slide>", raw, re.S)

seen = {}
bad = []
for i, s in enumerate(slides, 1):
    texts = [re.sub(r"<[^>]+>", "", t).strip() for t in re.findall(r"<p>(.*?)</p>", s, re.S)]
    for j, t in enumerate(texts):
        m = re.fullmatch(r"B\d{4}-[A-Z0-9]{6}", t)
        if m and j > 0:
            code = t
            name = texts[j - 1]
            if code in seen:
                bad.append(("重复", code, i))
            seen[code] = name
            if code not in rows:
                bad.append(("源表无此编码", code, i))
            elif rows[code] != name:
                bad.append(("名称不一致", code, name, rows[code], i))

missing = [c for c in rows if c not in seen]
print("幻灯片客户数:", len(seen), "缺失:", missing)
print("问题:", bad if bad else "无")
