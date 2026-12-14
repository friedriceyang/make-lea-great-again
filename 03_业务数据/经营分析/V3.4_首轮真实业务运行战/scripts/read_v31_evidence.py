# -*- coding: utf-8 -*-
import csv, os, json
V31 = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\分析成果"
ids = ["B3797-YNA570","B1089-JSB035","B0037-HLA001","B3606-AHL479","B3703-HLA462",
       "B3591-SHA476","B3551-HNA459","B3903-HEA564","B3077-HBH444","B4163-YND582"]
for fn in ["客户画像库.csv","客户经营作战清单.csv"]:
    p = os.path.join(V31, fn)
    print("="*20, fn, "存在:", os.path.exists(p))
    if not os.path.exists(p): continue
    with open(p, encoding="utf-8-sig") as f:
        rd = list(csv.DictReader(f))
        print("表头:", list(rd[0].keys()) if rd else "空")
        for row in rd:
            key = row.get("客户编码") or row.get("cust_id") or ""
            if key in ids:
                print(json.dumps(row, ensure_ascii=False))
