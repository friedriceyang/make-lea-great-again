# -*- coding: utf-8 -*-
import csv, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
rows = [r for r in csv.DictReader(open(CSV, encoding="utf-8-sig")) if "臻庆" in r["服务商账号"]]
print("臻庆行数:", len(rows), "金额合计:", round(sum(float(r["订单金额"]) for r in rows), 2))
big = [r for r in rows if float(r["订单金额"]) >= 100000]
print(">=10万 笔数:", len(big), "金额:", round(sum(float(r["订单金额"]) for r in big), 2))
for r in sorted(rows, key=lambda x: -float(x["订单金额"])):
    print(r["下单时间"][:10], r["来源"], r["订单编号"], r["订单金额"], r["状态"], r["项目名称"])
