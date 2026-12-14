# -*- coding: utf-8 -*-
import glob, xml.etree.ElementTree as ET, os
PAGES = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\pages"
ok = True
for f in sorted(glob.glob(os.path.join(PAGES, "page-*.xml"))):
    try:
        ET.parse(f)
        print(os.path.basename(f), "OK")
    except Exception as e:
        ok = False
        print(os.path.basename(f), "ERROR", e)
print("ALL OK" if ok else "HAS ERROR")
