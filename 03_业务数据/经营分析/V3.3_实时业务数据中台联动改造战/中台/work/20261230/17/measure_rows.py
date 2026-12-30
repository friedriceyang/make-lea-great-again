from PIL import Image
import numpy as np
# 用未标注原图量行
src = r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261230_1710.png"
im = Image.open(src).convert("RGB"); a = np.array(im).astype(int)
# 姓名列（第一列）x 1398..1500 内亮色文字像素
sub = a[790:1305, 1398:1560, :]
bright = (sub.sum(axis=2) > 520).sum(axis=1)
runs=[]; start=None
for i,v in enumerate(bright):
    if v>=3 and start is None: start=i
    elif v<3 and start is not None:
        runs.append((790+start, 790+i-1)); start=None
print("text bands (y_start,y_end):")
for r in runs: print(r, (r[0]+r[1])//2)
