# -*- coding: utf-8 -*-
import csv, openpyxl, os
MASTER = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
wb = openpyxl.load_workbook(MASTER, data_only=True)
ws = wb["商机主台账"]
rows = list(ws.iter_rows(values_only=True))
h = rows[0]
bi = h.index("预算"); di = h.index("截止时间"); si = h.index("商机状态"); gi = h.index("商机等级")
for i, r in enumerate(rows[1:], start=2):
    print(i, "|", r[gi], "|", r[si], "|", str(r[di])[:22], "|", str(r[bi])[:40])
print("---- 任务 ----")
with open(r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\跟进任务台账.csv", encoding="utf-8-sig") as f:
    for r in csv.reader(f):
        print(r[0], r[6], r[7])
