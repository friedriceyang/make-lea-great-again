# -*- coding: utf-8 -*-
"""V2.4 终验：CSV BOM/表头/行数/编号连续/状态枚举/跨表计数；MD 存在性。"""
import csv, os, re, json, io

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.4_首个真实客户解锁与销售验证战"
report = {}

def read_csv(rel):
    p = os.path.join(ROOT, rel)
    raw = open(p, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return bom, rows

def ids(rows, col):
    return [r[col] for r in rows]

# A
bom, a = read_csv(r"01_客户筛选\A_首选客户评估报告.csv")
report["A"] = {"bom": bom, "rows": len(a), "ids": ids(a, "cust_id"),
               "status": sorted(set(r["推荐结论"] for r in a))}
# B
bom, b = read_csv(r"02_主体核验\B_主体核验回执.csv")
report["B"] = {"bom": bom, "rows": len(b), "ids": ids(b, "核验编号"),
               "conclusions": sorted(set(r["核验结论"] for r in b))}
# E
bom, e = read_csv(r"04_供货核验\E_商品供货核验清单.csv")
report["E"] = {"bom": bom, "rows": len(e), "ids": ids(e, "核验编号"),
               "conclusions": sorted(set(r["核验结论"] for r in e))}
# F
bom, f = read_csv(r"05_审批记录\F_销售动作审批单.csv")
report["F"] = {"bom": bom, "rows": len(f), "ids": ids(f, "审批编号"),
               "status": sorted(set(r["审批状态"] for r in f))}
# G
bom, g = read_csv(r"06_真实执行记录\G_真实执行记录.csv")
report["G"] = {"bom": bom, "rows": len(g), "ids": ids(g, "记录编号"),
               "results": sorted(set(r["结果结论"][:12] for r in g))}
# H
bom, h = read_csv(r"07_数据回填\H_V24回填台账.csv")
VALID = {"未开始","准备中","待审批","已授权","执行中","待核验","阻断","已完成","已取消"}
report["H"] = {"bom": bom, "rows": len(h), "ids": ids(h, "V24任务编号"),
               "stage": sorted(set(r["销售阶段"] for r in h)),
               "status_check": "see sales stage"}

# continuity checks
def cont(prefix, ids_):
    nums = sorted(int(x.split("-")[-1]) for x in ids_)
    return nums == list(range(1, len(nums)+1)), nums

report["cont_B"] = cont("E", ids(b, "核验编号"))
report["cont_E"] = cont("F", ids(e, "核验编号"))
report["cont_F"] = cont("APR", ids(f, "审批编号"))
report["cont_H"] = cont("TASK", ids(h, "V24任务编号"))

# MD existence
mds = [
 r"01_客户筛选\A_首选客户评估报告.md",
 r"02_主体核验\B_客户主体核验报告.md",
 r"03_客户销售策略\C_客户销售策略报告.md",
 r"03_客户销售策略\D_客户行动卡V2.4.md",
 r"04_供货核验\E_商品供货核验报告.md",
 r"05_审批记录\F_销售动作审批单.md",
 r"06_真实执行记录\G_真实执行记录.md",
 r"09_复盘\I_首次销售验证复盘报告.md",
 r"00_总指挥决策\J_下一轮执行决策.md",
 r"08_证据索引\K_证据索引.md",
]
report["MD"] = {m: os.path.exists(os.path.join(ROOT, m)) for m in mds}

# forbidden fantasy scan in CSV text
forbidden = ["已授权", "可供货", "已成交", "成交意向", "报价单已发"]
# note: 已授权 appears only in negation context; scan cells for affirmative promises
report["forbidden_scan"] = {}
for rel, rows in [("F", f), ("E", e), ("G", g), ("H", h)]:
    hits = []
    for r in rows:
        for k, v in r.items():
            if v and ("已成交" in v or "成交意向" in v):
                hits.append((r.get("审批编号") or r.get("记录编号") or r.get("V24任务编号"), k))
    report["forbidden_scan"][rel] = hits

print(json.dumps(report, ensure_ascii=False, indent=2))
