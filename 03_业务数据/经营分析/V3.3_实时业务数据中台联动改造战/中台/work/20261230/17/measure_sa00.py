from PIL import Image
import numpy as np
src = r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261230_1710_标注.png"
im = Image.open(src).convert("RGB")
a = np.array(im)
# yellow mask
mask = (a[:,:,0] > 230) & (a[:,:,1] > 190) & (a[:,:,2] < 80)
ys, xs = np.where(mask)
print("yellow bbox", xs.min(), ys.min(), xs.max(), ys.max())
# look at the table region column x=1500 (inside table) for horizontal separator lines
col = a[760:1320, 1500, :].astype(int)
# print rows where brightness jumps (separator lines light)
for i in range(1, len(col)):
    if col[i].sum() > 380 and col[i-1].sum() < 300:
        print("line candidate y=", 760+i, col[i])
