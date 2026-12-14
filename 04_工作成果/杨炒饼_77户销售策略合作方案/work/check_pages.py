# -*- coding: utf-8 -*-
"""页面 XML 机械自检（Organizer 用）：字号、边界、根元素、编码覆盖。"""
import sys, os, re, json, glob
import xml.etree.ElementTree as ET

NS = "{https://www.larkoffice.com/sml/2.0}"
W = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"

def check(path, expect_codes=None):
    errs = []
    raw = open(path, encoding="utf-8").read()
    if "<presentation" in raw:
        errs.append("包含 <presentation>")
    try:
        root = ET.fromstring(raw)
    except Exception as e:
        return [f"XML 解析失败: {e}"], []
    if root.tag != NS + "slide":
        errs.append(f"根元素不是单页 slide: {root.tag}")
    texts = []
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag == "content":
            fs = el.get("fontSize")
            if fs is None:
                errs.append("content 缺 fontSize")
            elif float(fs) < 12:
                errs.append(f"字号过小 {fs}: {''.join(el.itertext())[:18]}")
            texts.append("".join(el.itertext()))
        if tag in ("shape", "line", "img", "icon", "embed", "chart"):
            if tag == "line":
                xs = [float(el.get("startX", 0)), float(el.get("endX", 0))]
                ys = [float(el.get("startY", 0)), float(el.get("endY", 0))]
                if max(xs) > 960 or max(ys) > 540:
                    errs.append(f"line 越界 {xs} {ys}")
                continue
            x = float(el.get("topLeftX", 0)); y = float(el.get("topLeftY", 0))
            w = float(el.get("width", 0)); h = float(el.get("height", 0))
            if x + w > 960.5:
                errs.append(f"{tag} 右越界 x={x} w={w}")
            if y + h > 540.5:
                errs.append(f"{tag} 下越界 y={y} h={h}")
        if tag == "icon":
            fill = el.find(f"{NS}fill/{NS}fillColor")
            if fill is None:
                errs.append("icon 缺不透明填充")
    codes = re.findall(r"B\d{4}-[A-Z]{3}\d{3}", raw)
    if expect_codes is not None:
        missing = [c for c in expect_codes if c not in codes]
        extra = [c for c in set(codes) if c not in expect_codes]
        if missing:
            errs.append(f"缺客户: {missing}")
        if extra:
            errs.append(f"多出客户: {extra}")
    return errs, texts

if __name__ == "__main__":
    pages = json.load(open(os.path.join(W, "card_pages.json"), encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(W, "xml", "*.xml")))
    bad = 0
    for f in files:
        base = os.path.basename(f)
        exp = None
        m = re.match(r"(\d\d)-([ABCD])(\d)\.xml", base)
        if m:
            idx = int(m.group(1)) - 8
            if 1 <= idx <= 17:
                exp = [c["编码"] for c in pages[idx - 1]["客户"]]
        errs, texts = check(f, exp)
        status = "OK " if not errs else "FAIL"
        if errs:
            bad += 1
        print(f"{status} {base}  文本{len(texts)}条")
        for e in errs[:8]:
            print("    -", e)
    print("失败页数:", bad)
