# -*- coding: utf-8 -*-
import openpyxl, pathlib, csv, re
BASE = pathlib.Path(r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账")
wb = openpyxl.load_workbook(BASE / "台账汇总_20261127.xlsx")
print("工作表:", wb.sheetnames)
for ws in wb.worksheets:
    print(f"  {ws.title}: {ws.max_row-1} 行 x {ws.max_column} 列")

# 编号唯一性与悬空检查
opp = list(csv.DictReader(open(BASE.parent/"01_子AgentA_商机提取"/"商机台账_提取稿.csv", encoding="utf-8-sig")))
cust = list(csv.DictReader(open(BASE.parent/"02_子AgentB_客户档案"/"客户档案.csv", encoding="utf-8-sig")))
task = list(csv.DictReader(open(BASE.parent/"02_子AgentB_客户档案"/"跟进任务台账.csv", encoding="utf-8-sig")))
iss = list(csv.DictReader(open(BASE.parent/"03_子AgentC_质检"/"数据质量与风险台账_检查稿.csv", encoding="utf-8-sig")))

opp_ids = [r["商机编号"] for r in opp]
assert len(opp_ids) == len(set(opp_ids)), "OP 重号"
cust_ids = [r["客户编号"] for r in cust]
assert len(cust_ids) == len(set(cust_ids)), "CUST 重号"
task_ids = [r["任务编号"] for r in task]
assert len(task_ids) == len(set(task_ids)), "TASK 重号"
iss_ids = [r["数据问题编号"] for r in iss]
assert len(iss_ids) == len(set(iss_ids)), "ISS 重号"

# 关联悬空
op_set = set(opp_ids)
for c in cust:
    for oid in [x.strip() for x in c["当前关联商机"].replace("，","、").split("、") if x.strip()]:
        assert oid in op_set, f"悬空商机 {oid}"
for t in task:
    for oid in [x.strip() for x in t["关联商机编号"].replace("，","、").split("、") if x.strip()]:
        assert oid in op_set, f"任务悬空商机 {oid}"
    for cid in [x.strip() for x in t["关联客户编号"].replace("，","、").split("、") if x.strip()]:
        assert cid in cust_ids, f"任务悬空客户 {cid}"

# 池别隔离
pool = [r["商机编号"] for r in opp if r["商机状态"].startswith("有效")]
assert len(pool) == 9, len(pool)
d = [r["商机编号"] for r in opp if r["商机状态"]=="排除"]
e = [r["商机编号"] for r in opp if r["商机状态"]=="过期存档"]
assert len(d)==6 and len(e)==13

# 截止时间抽查
for oid, key in [("OP-20261127-001","2026-12-18 09:30"),("OP-20261127-002","2026-12-16 09:00"),("OP-20261127-003","2026-12-02 18:45"),("OP-20261127-007","2026-12-10 09:00")]:
    row = next(r for r in opp if r["商机编号"]==oid)
    assert key in row["截止时间"], (oid, row["截止时间"])

print("\n验收通过：编号唯一；关联无悬空；有效池 9 / 排除 6 / 过期 13；关键截止时间一致。")
print("OP:", len(opp), "CUST:", len(cust), "TASK:", len(task), "ISS:", len(iss))
