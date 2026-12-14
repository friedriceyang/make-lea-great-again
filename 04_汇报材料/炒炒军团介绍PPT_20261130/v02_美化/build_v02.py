# -*- coding: utf-8 -*-
"""
把本地底稿 17 页按 MAS PDF 参考风格做样式映射：
- 背景白 -> 浅灰白 #F4F6F8（封面除外）
- 强调棕金 -> 墨绿 #006E69
- 深墨蓝微调 -> #0F2634
- 浅蓝灰卡片底 -> 白 + 浅灰描边
- 隔行浅底 -> 浅灰白
- 文字中性化
仅改样式，不改文字、数字、坐标与备注。
"""
import re, os, glob, json

SRC = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130"
OUT = os.path.join(SRC, "v02_美化", "pages")
os.makedirs(OUT, exist_ok=True)

# 颜色映射：归一化旧值 -> 新值
COLOR_MAP = {
    "180, 120, 45": "0, 110, 105",      # 棕金强调 -> 墨绿
    "180,120,45": "0,110,105",
    "22, 40, 60": "15, 38, 52",         # 深墨蓝
    "22,40,60": "15,38,52",
    "236, 241, 246": "255, 255, 255",   # 卡片底 -> 白
    "236,241,246": "255,255,255",
    "247, 249, 251": "244, 246, 248",   # 隔行浅底 -> 浅灰白
    "247,249,251": "244,246,248",
    "74, 90, 110": "74, 90, 102",
    "74,90,110": "74,90,102",
    "31, 34, 38": "19, 42, 59",
    "31,34,38": "19,42,59",
    "31, 35, 41": "19, 42, 59",
    "31,35,41": "19,42,59",
    "204, 213, 225": "221, 228, 232",
    "204,213,225": "221,228,232",
    "99, 106, 113": "110, 122, 130",
    "99,106,113": "110,122,130",
    "153, 159, 166": "140, 150, 158",
    "153,159,166": "140,150,158",
}

def remap_color(m):
    body = m.group(1)
    for old, new in COLOR_MAP.items():
        if old in body:
            body = body.replace(old, new)
    return f"rgb({body})"

def replace_colors(xml):
    # 兼容 rgb(...) 与 rgba(...,1)：把内部数字部分归一替换
    def repl(m):
        inner = m.group(1)
        parts = [p.strip() for p in inner.split(",")[:3]]
        key = ",".join(parts)
        key_sp = ", ".join(parts)
        if key in COLOR_MAP:
            new = COLOR_MAP[key]
        elif key_sp in COLOR_MAP:
            new = COLOR_MAP[key_sp]
        else:
            return m.group(0)
        nparts = [p.strip() for p in new.split(",")]
        return f"rgb({nparts[0]}, {nparts[1]}, {nparts[2]})"
    xml = re.sub(r"rgba?\(\s*([^)]+)\)", repl, xml)
    return xml

files = sorted(glob.glob(os.path.join(SRC, "page-*.xml")),
               key=lambda p: int(re.search(r"page-(\d+)", p).group(1)))
for f in files:
    n = int(re.search(r"page-(\d+)", f).group(1))
    x = open(f, encoding="utf-8").read()
    if n != 1:  # 内容页背景浅灰白
        x = re.sub(r'<style><fill><fillColor color="rgb\(255,\s*255,\s*255\)"/></fill></style>',
                   '<style><fill><fillColor color="rgb(244, 246, 248)"/></fill></style>', x)
    x = replace_colors(x)
    out = os.path.join(OUT, f"page-{n:02d}.xml")
    open(out, "w", encoding="utf-8").write(x)
    print(f"p{n:02d} -> {out}")
print("done")
