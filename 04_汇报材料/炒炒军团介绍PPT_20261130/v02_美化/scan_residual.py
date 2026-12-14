# -*- coding: utf-8 -*-
import glob, os, re
PAGES = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\pages"
allowed = {
 "15, 38, 52","19, 42, 59","0, 110, 105","255, 255, 255","244, 246, 248",
 "221, 228, 232","74, 90, 102","110, 122, 130","140, 150, 158","226, 232, 236",
 "150, 164, 172","120, 136, 146","45, 212, 191",
}
for f in sorted(glob.glob(os.path.join(PAGES, "page-*.xml"))):
    txt = open(f, encoding="utf-8").read()
    for m in re.finditer(r"rgba?\(\s*([^)]+)\)", txt):
        inner = re.sub(r"\s+", " ", m.group(1)).strip()
        base = inner.rsplit(",", 1)[0] if "," in inner else inner
        base = re.sub(r"\s+", " ", base).strip()
        if base not in allowed:
            print(os.path.basename(f), "::", m.group(0))
print("--- done ---")
