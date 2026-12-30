from PIL import Image
import os
w = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261230\17"
jobs = [
 (r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261229_1712_标注.png", os.path.join(w,"crop_sa00_1229.png")),
 (r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261230_1710_标注.png", os.path.join(w,"crop_sa00_1230.png")),
]
for src, dst in jobs:
    im = Image.open(src).convert("RGB")
    print(src, im.size)
    crop = im.crop((1390, 790, 1905, 1300))
    crop.save(dst)
    print("saved", dst)
