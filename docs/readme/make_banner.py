# -*- coding: utf-8 -*-
"""炒炒军团 README Banner —— 赛博朋克主题版
用法: python banner_cyber.py <截图路径> <输出路径> <副标题> <角标页名>
"""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

SHOT = sys.argv[1] if len(sys.argv) > 1 else r"D:\makeleagreatagain\.tmp\shot_fy.png"
OUT = sys.argv[2] if len(sys.argv) > 2 else r"D:\makeleagreatagain\.tmp\banner_cyber_fy.png"
SUBTITLE = sys.argv[3] if len(sys.argv) > 3 else "军政企电商采购的 AI 作战团队"
PAGETAG = sys.argv[4] if len(sys.argv) > 4 else "业绩视图"

W, H = 1800, 700
SS = 2
CW, CH = W * SS, H * SS

FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_RG = r"C:\Windows\Fonts\msyh.ttc"
CYAN = (0, 229, 255)
MAGENTA = (255, 45, 149)
YELLOW = (255, 230, 0)


def f(path, size):
    return ImageFont.truetype(path, size * SS)


def bg_cyber():
    top = np.array([3, 5, 10], dtype=float)
    bot = np.array([8, 6, 16], dtype=float)
    t = np.linspace(0, 1, CH)[:, None, None]
    arr = np.broadcast_to(top, (CH, CW, 3)) * (1 - t) + np.broadcast_to(bot, (CH, CW, 3)) * t
    arr = arr.copy()
    yy, xx = np.mgrid[0:CH, 0:CW]
    for cx, cy, sx, sy, col in [
        (CW * 0.16, CH * 0.02, CW * 0.30, CH * 0.45, (0, 46, 74)),      # 左上青光
        (CW * 0.97, CH * 0.88, CW * 0.26, CH * 0.55, (72, 8, 54)),      # 右下洋红
        (CW * 0.60, CH * 0.10, CW * 0.20, CH * 0.36, (16, 12, 52)),      # 中上紫
    ]:
        g = np.exp(-(((xx - cx) ** 2) / (2 * sx ** 2) + ((yy - cy) ** 2) / (2 * sy ** 2)))
        arr += g[:, :, None] * np.array(col, dtype=float)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # 透视网格地面（左下）
    vx, vy = CW * 0.30, CH * 0.28          # 灭点
    grid_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    dg = ImageDraw.Draw(grid_layer, "RGBA")
    for i in range(-9, 10):
        x_end = CW * 0.30 + i * 230 * SS
        dg.line([(vx, vy), (x_end, CH)], fill=(0, 200, 240, 26), width=SS)
    for k in range(1, 11):
        y = vy + (CH - vy) * (k / 10.0) ** 2
        dg.line([(0, y), (CW, y)], fill=(0, 200, 240, 18), width=SS)
    clip = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(clip).rectangle([0, int(CH * 0.46), CW, CH], fill=255)
    grid_layer.putalpha(Image.composite(grid_layer.split()[-1], Image.new("L", (CW, CH), 0), clip))
    img = Image.alpha_composite(img, grid_layer)

    # 扫描线
    for y in range(0, CH, 4 * SS):
        d.line([(0, y), (CW, y)], fill=(0, 0, 0, 26), width=SS)

    # 噪点
    rnd = random.Random(7)
    for _ in range(9000):
        x, y = rnd.randrange(CW), rnd.randrange(CH)
        a = rnd.randint(6, 22)
        d.point((x, y), fill=(200, 230, 255, a))

    # 暗角
    vig = Image.new("L", (CW, CH), 0)
    dv = ImageDraw.Draw(vig)
    dv.ellipse([-CW * 0.12, -CH * 0.30, CW * 1.12, CH * 1.30], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120 * SS))
    dark = Image.new("RGBA", (CW, CH), (0, 0, 0, 205))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)
    # 左侧暗场（保证文字区对比）
    xx2 = np.linspace(1.0, 0.0, CW)[None, :, None]
    xx2 = np.clip((xx2 - 0.30) / 0.55, 0, 1)
    a = np.asarray(img, dtype=float)
    a[:, :, :3] = a[:, :, :3] * (0.55 + 0.45 * xx2)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    return img


def rounded_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=r, fill=255)
    return m


def find_coeffs(dst, src):
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        m.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    A = np.array(m, dtype=float)
    B = np.array(src, dtype=float).reshape(8)
    return np.linalg.solve(A.T @ A, A.T @ B)


def add_card(bg):
    shot = Image.open(SHOT).convert("RGB")
    sw, sh = shot.size
    shot = shot.crop((0, 0, sw, int(sh * 0.985)))
    pad = 6 * SS
    cw = 1440
    chh = int(cw * shot.size[1] / shot.size[0])
    shot = shot.resize((cw, chh), Image.LANCZOS)
    card = Image.new("RGBA", (cw + pad * 2, chh + pad * 2), (10, 14, 22, 255))
    card.paste(shot, (pad, pad))
    # 霓虹描边
    d = ImageDraw.Draw(card, "RGBA")
    d.rounded_rectangle([0, 0, card.size[0] - 1, card.size[1] - 1],
                        radius=22 * SS, outline=CYAN + (190,), width=3 * SS)
    card.putalpha(rounded_mask(card.size, 22 * SS))
    card = Image.alpha_composite(Image.new("RGBA", card.size, (0, 0, 0, 0)), card)

    cw2, ch2 = card.size
    cx, cy = 1300 * SS, 376 * SS
    w = 846 * SS
    h = w * ch2 / cw2
    dst = [
        (cx - w / 2 + 18 * SS, cy - h / 2 - 26 * SS),
        (cx + w / 2 + 10 * SS, cy - h / 2 - 62 * SS),
        (cx + w / 2 - 12 * SS, cy + h / 2 - 14 * SS),
        (cx - w / 2 - 14 * SS, cy + h / 2 + 26 * SS),
    ]
    src = [(0, 0), (cw2, 0), (cw2, ch2), (0, ch2)]
    warped = card.transform((CW, CH), Image.PERSPECTIVE, find_coeffs(dst, src), Image.BICUBIC)
    alpha = warped.split()[-1]

    # 青色外发光
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    glow.putalpha(alpha.filter(ImageFilter.GaussianBlur(30 * SS)))
    glow = Image.composite(Image.new("RGBA", (CW, CH), CYAN + (110,)), glow, glow.split()[-1])
    bg.alpha_composite(glow)
    # 黑影
    sh_ = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sh_.putalpha(alpha.filter(ImageFilter.GaussianBlur(22 * SS)))
    sh_ = Image.composite(Image.new("RGBA", (CW, CH), (0, 0, 0, 170)), sh_, sh_.split()[-1])
    off = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    off.paste(sh_, (0, 18 * SS))
    bg.alpha_composite(off)
    bg.alpha_composite(warped)
    return bg


def neon_text(bg, xy, text, font, fill=(240, 250, 255), glow=CYAN, strength=150, spread=10):
    """带霓虹辉光的文字"""
    layer = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(layer).text(xy, text, font=font, fill=255)
    g1 = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    g1.putalpha(layer.filter(ImageFilter.GaussianBlur(spread * SS)))
    g1 = Image.composite(Image.new("RGBA", (CW, CH), glow + (strength,)), g1, g1.split()[-1])
    bg.alpha_composite(g1)
    # 洋红偏移
    g2 = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    m = layer.filter(ImageFilter.GaussianBlur(4 * SS))
    m = Image.fromarray(np.roll(np.array(m), 3 * SS, axis=1))
    g2.putalpha(m)
    g2 = Image.composite(Image.new("RGBA", (CW, CH), MAGENTA + (70,)), g2, g2.split()[-1])
    bg.alpha_composite(g2)
    # 实字
    d = ImageDraw.Draw(bg)
    d.text(xy, text, font=font, fill=fill)


def pill(bg, x, y, text, color, font):
    d = ImageDraw.Draw(bg, "RGBA")
    pad_x, hgt, dot = 26 * SS, 62 * SS, 12 * SS
    tw = d.textlength(text, font=font)
    w = pad_x * 2 + dot + 12 * SS + tw
    d.rounded_rectangle([x, y, x + w, y + hgt], radius=hgt / 2,
                        fill=(8, 16, 26, 210), outline=color + (140,), width=2 * SS)
    cyd = y + hgt / 2
    d.ellipse([x + pad_x, cyd - dot / 2, x + pad_x + dot, cyd + dot / 2], fill=color + (255,))
    d.text((x + pad_x + dot + 12 * SS, cyd), text, font=font, fill=(226, 244, 255), anchor="lm")
    return x + w


def hud(bg):
    d = ImageDraw.Draw(bg, "RGBA")
    m, L = 44 * SS, 54 * SS
    for (x, y, dx, dy) in [(m, m, 1, 1), (CW - m, m, -1, 1), (m, CH - m, 1, -1), (CW - m, CH - m, -1, -1)]:
        d.line([(x, y), (x + dx * L, y)], fill=CYAN + (120,), width=2 * SS)
        d.line([(x, y), (x, y + dy * L)], fill=CYAN + (120,), width=2 * SS)



def main():
    bg = bg_cyber()
    bg = add_card(bg)
    hud(bg)
    d = ImageDraw.Draw(bg, "RGBA")
    LX = 92 * SS

    # 顶部标签
    fc = f(FONT_BD, 22)
    label = "● 实战运行中   |   七岗 AI · 中台 V3.4"
    lw = d.textlength(label, font=fc)
    d.rounded_rectangle([LX, 62 * SS, LX + lw + 46 * SS, 62 * SS + 46 * SS], radius=23 * SS,
                        fill=(6, 14, 22, 235), outline=CYAN + (170,), width=2 * SS)
    d.text((LX + 23 * SS, 62 * SS + 23 * SS), label, font=fc, fill=(150, 246, 255), anchor="lm")

    # 大标题
    neon_text(bg, (LX - 6 * SS, 112 * SS), "炒炒军团", f(FONT_BD, 168))

    # 副标题
    d.text((LX, 352 * SS), SUBTITLE, font=f(FONT_BD, 46), fill=(196, 212, 232))
    d.line([LX, 350 * SS, LX + 300 * SS, 350 * SS], fill=CYAN + (90,), width=2 * SS)

    # 胶囊
    fp = f(FONT_BD, 27)
    x = LX
    for t, c in [("找得到商机", CYAN), ("摸得清客户", MAGENTA), ("算得明业绩", YELLOW)]:
        x = pill(bg, x, 432 * SS, t, c, fp) + 16 * SS

    # 一行灰字
    d.text((LX, 530 * SS), "全国盘 · 军网 JW × 京东 JD · 数据中台实时回流",
           font=f(FONT_RG, 28), fill=(122, 140, 162))

    # 七岗署名
    d.line([LX, 588 * SS, LX + 660 * SS, 588 * SS], fill=CYAN + (55,), width=2 * SS)
    d.text((LX, 612 * SS), "00杨炒饭 指挥  ·  01杨炒面 商机  ·  02杨炒粉 客户  ·  03杨炒饼 策略",
           font=f(FONT_RG, 25), fill=(132, 150, 172))
    d.text((LX, 650 * SS), "04杨炒蛋 交付  ·  05杨炒锅 数据  ·  06杨炒勺 复盘",
           font=f(FONT_RG, 25), fill=(132, 150, 172))

    # 版本角标
    fv = f(FONT_BD, 22)
    tag = "V3.4 · 2026-12-15"
    tw = d.textlength(tag, font=fv)
    d.rounded_rectangle([CW - 92 * SS - tw - 36 * SS, CH - 64 * SS, CW - 92 * SS, CH - 22 * SS],
                        radius=21 * SS, fill=(6, 14, 22, 235), outline=CYAN + (130,), width=2 * SS)
    d.text((CW - 92 * SS - 18 * SS, CH - 43 * SS), tag, font=fv, fill=(160, 246, 255), anchor="rm")

    out = bg.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(OUT, "PNG", optimize=True)
    print("saved", OUT, out.size, os.path.getsize(OUT), "bytes")


main()




