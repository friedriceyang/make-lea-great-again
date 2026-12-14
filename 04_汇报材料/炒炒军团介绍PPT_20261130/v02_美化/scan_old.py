# -*- coding: utf-8 -*-
import glob, os, re
PAGES = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\pages"
old = ["180, 120, 45","22, 40, 60","236, 241, 246","247, 249, 251","74, 90, 110",
       "31, 34, 38","31, 35, 41","204, 213, 225","99, 106, 113","153, 159, 166",
       "230,196,138","230, 196, 138"]
for f in sorted(glob.glob(os.path.join(PAGES, "page-*.xml"))):
    txt = open(f, encoding="utf-8").read()
    norm = re.sub(r"\s+", "", txt)
    for o in old:
        if re.sub(r"\s+", "", o) in norm:
            print(os.path.basename(f), "::", o)
print("--- done ---")
