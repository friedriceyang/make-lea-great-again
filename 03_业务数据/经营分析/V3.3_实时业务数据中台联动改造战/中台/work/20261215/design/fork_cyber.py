# -*- coding: utf-8 -*-
"""复制中台源码为 nightcity_v331，并派生 build_v331_cyber.py（不覆盖 index.html）。"""
import io, os, shutil

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC_NC = os.path.join(ZT, "nightcity")
DST_NC = os.path.join(ZT, "nightcity_v331")

os.makedirs(os.path.join(DST_NC, "src"), exist_ok=True)
os.makedirs(os.path.join(DST_NC, "data"), exist_ok=True)
os.makedirs(os.path.join(DST_NC, "dist"), exist_ok=True)
for rel in ("src/china-map.json", "src/template.html", "data/bg-cyber.jpg", "data/avatar.b64"):
    s = os.path.join(SRC_NC, rel.replace("/", os.sep))
    d = os.path.join(DST_NC, rel.replace("/", os.sep))
    if os.path.exists(s):
        shutil.copyfile(s, d)
        print("copy", rel, os.path.getsize(d))

b = io.open(os.path.join(ZT, "scripts", "build_nightcity.py"), encoding="utf-8").read()
b = b.replace("NC = ROOT + r'\\nightcity'", "NC = ROOT + r'\\nightcity_v331'")
cut = b.index("# ---------- 同步为中台默认首页")
b = b[:cut] + '''# ---------- V3.3.1 改造版：只写 reports，不动 index.html ----------
out = ROOT + r'\\reports\\中台V3.3.1_赛博_20261215.html'
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(tpl)
print("built preview:", out, len(tpl.encode("utf-8")), "bytes")
print("index.html 未改动（旧版保留）")
'''
open(os.path.join(ZT, "scripts", "build_v331_cyber.py"), "w", encoding="utf-8", newline="\n").write(b)
print("derived build_v331_cyber.py", len(b.encode("utf-8")), "B")