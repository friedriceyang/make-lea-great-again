from PIL import Image
import numpy as np
p = r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261230_1710_标注.png"
a = np.array(Image.open(p).convert("RGB"))
m = (a[:,:,0] > 230) & (a[:,:,1] > 190) & (a[:,:,2] < 80)
ys, xs = np.where(m)
print("yellow bbox", xs.min(), ys.min(), xs.max(), ys.max())
Image.open(p).crop((1390, 950, 1905, 1300)).save(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261230\17\crop_sa00_fixed.png")
