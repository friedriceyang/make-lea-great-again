# -*- coding: utf-8 -*-
"""给白填充的卡片型形状加浅灰描边；不动背景 style、表格 td、文本框。"""
import re, os, glob

PAGES = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\pages"
files = sorted(glob.glob(os.path.join(PAGES, "page-*.xml")))

CARD = re.compile(
    r'(<shape\b[^>]*type="(?:rect|round-rect|ellipse)"[^>]*>\s*<fill><fillColor color="rgb\(255,\s*255,\s*255\)"/></fill>)'
)
BORDER = '<border color="rgb(221, 228, 232)" width="1"/>'

def repl(m):
    head = m.group(1)
    if "<border" in head:
        return head
    return head + "\n      " + BORDER

for f in files:
    x = open(f, encoding="utf-8").read()
    x2 = CARD.sub(repl, x)
    open(f, "w", encoding="utf-8").write(x2)
    print(os.path.basename(f), "bordered:", x2.count(BORDER))
print("done")
