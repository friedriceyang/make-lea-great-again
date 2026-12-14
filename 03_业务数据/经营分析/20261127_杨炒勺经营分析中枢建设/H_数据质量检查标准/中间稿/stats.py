# -*- coding: utf-8 -*-
import csv, re, openpyxl
MASTER = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"
HIST = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\历史采购明细表.csv"
TASK = r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\02_子AgentB_客户档案\跟进任务台账.csv"
T01 = r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx"

wb = openpyxl.load_workbook(MASTER, data_only=True)
ws = wb["商机主台账"]; rows = list(ws.iter_rows(values_only=True)); h = rows[0]
bi = h.index("预算")
budget = [str(r[bi] or "") for r in rows[1:]]
no_num = [b for b in budget if not re.search(r"\d", b) and b not in ("未披露","待核实")]
marker = [b for b in budget if b in ("未披露","待核实")]
print("主台账商机:", len(budget), "| 无数字且非标记:", len(no_num), "| 未披露/待核实:", len(marker))

wb2 = openpyxl.load_workbook(T01, data_only=True)
t01 = list(wb2["商机台账"].iter_rows(values_only=True))
h2 = t01[0]; ti = h2.index("预算金额")
b01 = [str(r[ti] or "") for r in t01[1:]]
parseable = [b for b in b01 if re.search(r"\d", b) and "未披露" not in b and "待核实" not in b]
print("T01:", len(b01), "| 含数字可解析:", len(parseable), "| 不可解析:", len(b01)-len(parseable))

with open(HIST, encoding="utf-8-sig") as f:
    hr = list(csv.reader(f))
hh = hr[0]; ki = hh.index("金额口径（预算/成交/框架单价/下浮率分列）")
mixed = [r for r in hr[1:] if "预算" in r[ki] and ("框架单价" in r[ki] or "单价" in r[ki])]
print("历史明细:", len(hr)-1, "| 同行含预算+框架/单价口径:", len(mixed))

with open(TASK, encoding="utf-8-sig") as f:
    tr = list(csv.reader(f))
si = tr[0].index("执行状态")
from collections import Counter
print("任务状态:", Counter(r[si] for r in tr[1:]))
