from PIL import Image
im = Image.open(r"D:\MLGA\4查BI\output\BI_销售事业部看板(当月)_20261230_1710.png").convert("RGB")
im.crop((1394, 812, 1912, 1302)).resize((1036, 980)).save(r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261230\17\sa00_table_2x.png")
print("ok")
