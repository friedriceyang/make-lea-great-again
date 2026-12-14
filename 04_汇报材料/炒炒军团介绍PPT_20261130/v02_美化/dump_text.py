# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET, os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\readback\full.xml"
tree = ET.parse(P)
root = tree.getroot()
ns = ""
m = re.search(r"\{([^}]+)\}", root.tag)
if m: ns = "{" + m.group(1) + "}"

def txt(el):
    parts = []
    for p in el.iter(ns + "p"):
        s = "".join(t.text or "" for t in p.iter(ns + "span"))
        if not s:
            s = "".join(t.text or "" for t in p.iter())
        parts.append(s.strip())
    return [x for x in parts if x]

slides = root.findall(ns + "slide")
print("slides:", len(slides))
for i, sl in enumerate(slides, 1):
    sid = sl.get("id")
    print("\n========== p%02s  %s ==========" % (i, sid))
    for shape in sl.iter(ns + "shape"):
        c = shape.find(ns + "content")
        if c is not None:
            lines = txt(c)
            if lines:
                print(" | ".join(lines))
    note = sl.find(ns + "note")
    if note is not None:
        nl = txt(note)
        if nl:
            print("[备注]", " ".join(nl))
