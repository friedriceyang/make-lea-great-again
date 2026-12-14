# -*- coding: utf-8 -*-
import fitz, os, collections, json

PDF = r"D:\下载\一人成队_MAS工程与组织设计_v3_完整包与配置.pdf"
OUT = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化"
os.makedirs(OUT, exist_ok=True)

doc = fitz.open(PDF)
print("pages:", doc.page_count)
palette = collections.Counter()
text_dump = []
for i, page in enumerate(doc):
    txt = page.get_text("text").strip()
    text_dump.append(f"===== page {i+1} =====\n{txt[:1200]}")
    # collect drawing fill/stroke colors
    for d in page.get_drawings():
        for c in (d.get("fill"), d.get("color")):
            if c:
                hexc = "#%02X%02X%02X" % tuple(int(round(x*255)) for x in c)
                palette[hexc] += 1
    # sample pixel colors
    pix = page.get_pixmap(matrix=fitz.Matrix(0.6, 0.6))
    for py in range(0, pix.height, 8):
        for px in range(0, pix.width, 8):
            r, g, b = pix.pixel(px, py)[:3]
            palette["#%02X%02X%02X" % (r, g, b)] += 1
    # render first 8 pages
    if i < 8:
        pm = page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4))
        pm.save(os.path.join(OUT, f"ref_p{i+1}.png"))

with open(os.path.join(OUT, "pdf_text.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(text_dump))

top = palette.most_common(25)
print("TOP COLORS:")
for c, n in top:
    print(c, n)
