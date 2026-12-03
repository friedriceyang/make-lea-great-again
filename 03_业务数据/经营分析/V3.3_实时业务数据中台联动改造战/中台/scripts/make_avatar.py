#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""晶体中心头像处理：裁剪人脸 -> 圆形遮罩 -> 输出 data URI 到 nightcity/data/avatar.b64。
换头像时：替换 SRC 原图路径，跑本脚本，再重跑 build_nightcity.py 即可。
"""
from PIL import Image, ImageDraw
import base64, io, os, sys

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity'
OUT_PNG = ROOT + r'\verify\avatar_round.png'
OUT_B64 = ROOT + r'\data\avatar.b64'

# 原图路径（命令行第一个参数可覆盖）
SRC = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\LEA\AppData\Local\DoubaoWork\User Data\ClipboardTemp\c16eed87-a828-4631-b9d5-2cdbd1ae0157.png'
BOX = (12, 20, 138, 258)  # 人脸裁剪框（左上, 右上, 左下, 右下）

im = Image.open(SRC).convert('RGB')
crop = im.crop(BOX)
w, h = crop.size
side = min(w, h)
left, top = (w - side) // 2, (h - side) // 2
crop = crop.crop((left, top, left + side, top + side)).resize((256, 256), Image.LANCZOS)

mask = Image.new('L', (256, 256), 0)
ImageDraw.Draw(mask).ellipse((4, 4, 252, 252), fill=255)
avatar = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
avatar.paste(crop, (0, 0), mask)
avatar.save(OUT_PNG)

buf = io.BytesIO()
avatar.save(buf, format='PNG', optimize=True)
b64 = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
os.makedirs(os.path.dirname(OUT_B64), exist_ok=True)
open(OUT_B64, 'w', encoding='utf-8').write(b64)
print('avatar bytes', len(buf.getvalue()), 'b64 chars', len(b64), '->', OUT_B64)
