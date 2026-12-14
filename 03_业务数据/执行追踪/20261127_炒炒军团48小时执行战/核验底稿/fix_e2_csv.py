# -*- coding: utf-8 -*-
"""修复 E2 CSV 第21行结论字段内未转义的千分位逗号（500,000.00），保持 7 列 schema。
修复方式：csv.reader 解析后，把多出的第4/5字段合并回结论字段；其余行原样保留。
"""
import csv, io, sys, shutil, os

P = r"D:\makeleagreatagain\03_业务数据\执行追踪\20261127_炒炒军团48小时执行战\子AgentE_OP002准入\E2_证据索引.csv"
BAK = P + ".bak"
shutil.copy2(P, BAK)

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))

header = rows[0]
H = len(header)
fixed = 0
out = [header]
for r in rows[1:]:
    if len(r) == H:
        out.append(r)
    elif len(r) == H + 1:
        # 结论字段是第4列（index 3），被逗号劈成 index3/4；其余列顺序不变
        merged = r[:3] + [r[3] + "," + r[4]] + r[5:]
        assert len(merged) == H, (len(merged), merged)
        out.append(merged)
        fixed += 1
    else:
        raise SystemExit(f"无法自动修复：字段数 {len(r)} -> {r}")

with open(P, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerows(out)

print(f"fixed_rows={fixed} total={len(out)} header_cols={H}")
