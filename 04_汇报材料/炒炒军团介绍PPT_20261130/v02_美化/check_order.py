# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET, os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\readback\full2.xml"
tree = ET.parse(P); root = tree.getroot()
m = re.search(r"\{([^}]+)\}", root.tag); ns = "{"+m.group(1)+"}" if m else ""

def first_text(sl):
    for c in sl.iter(ns+"content"):
        for p in c.iter(ns+"p"):
            t = "".join(x.text or "" for x in p.iter(ns+"span")) or "".join(x.text or "" for x in p.iter())
            if t.strip(): return t.strip()
    return ""

slides = root.findall(ns+"slide")
print("total slides:", len(slides))
for i, sl in enumerate(slides, 1):
    print(f"{i:2d} {sl.get('id')}  {first_text(sl)[:40]}")

# 核对新页关键文字
new = [s for s in slides if s.get("id")=="pZS"]
if new:
    txt = "".join(t.text or "" for t in new[0].iter())
    for k in ["派单","制件","复核","交回","非本岗","直连须登记","送审不等于放行","退修"]:
        print("contains", k, ":", k in txt)
