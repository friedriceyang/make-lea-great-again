# -*- coding: utf-8 -*-
"""通用表格→PNG 渲染（独立，无其他依赖）。rows: list[dict]，row["色"]∈green/yellow/gray 控制行底色。"""
import os
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
GREEN, YELLOW, GRAY = (0, 150, 70), (230, 160, 0), (130, 130, 130)
BG = {"green": (226, 243, 229), "yellow": (255, 244, 190), "gray": (243, 243, 243)}


def _font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def render_table_png(rows, title, out_path, headers=None, widths=None, subtitle=None):
    if not rows:
        rows = [{"提示": "无数据", "色": "gray"}]
    headers = [h for h in (headers or list(rows[0].keys())) if h != "色"]
    W = 1400
    fh, fb = _font(22), _font(20)
    widths = widths or [W // len(headers)] * len(headers)
    scale = W / sum(widths); widths = [int(w * scale) for w in widths]
    pad, rh_head, rh_body = 14, 48, 40
    H = 90 + rh_head + rh_body * len(rows) + 40
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    d.text((30, 24), title, font=_font(28), fill=(20, 20, 20))
    d.text((30, 58), subtitle or f"生成 {datetime.now():%Y-%m-%d %H:%M}", font=_font(16), fill=(110, 110, 110))
    y = 90; x = 0
    for i, h in enumerate(headers):
        d.rectangle([x, y, x + widths[i], y + rh_head], fill=(235, 240, 250), outline=(200, 205, 215))
        d.text((x + pad, y + 12), str(h), font=fh, fill=(30, 30, 30)); x += widths[i]
    y += rh_head
    for row in rows:
        tone = row.get("色", "gray")
        fg = {"green": GREEN, "yellow": YELLOW, "gray": GRAY}[tone]
        x = 0
        for i, h in enumerate(headers):
            d.rectangle([x, y, x + widths[i], y + rh_body], fill=BG[tone], outline=(220, 224, 232))
            v = str(row.get(h, ""))
            while d.textlength(v, font=fb) > widths[i] - 2 * pad and len(v) > 4:
                v = v[:-2] + "…"
            d.text((x + pad, y + 8), v, font=fb, fill=fg if h == "状态" else (30, 30, 30)); x += widths[i]
        y += rh_body
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.save(out_path)
    return out_path
