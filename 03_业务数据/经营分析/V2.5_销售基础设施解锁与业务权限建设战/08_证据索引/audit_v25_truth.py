# -*- coding: utf-8 -*-
"""V2.5 交付物独立审计：文件/编号/表头/关联/空态/禁虚构抽查。"""
import csv, os, re, collections, json

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.5_销售基础设施解锁与业务权限建设战"

def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

report = {}

# 1. 主体表
ent = load(r"01_客户主体主数据\customer_entity.csv")
rel = load(r"01_客户主体主数据\customer_contact_relation.csv")
c_list = load(r"01_客户主体主数据\C_客户主体核验清单.csv")
report["entity_n"] = len(ent)
report["relation_n"] = len(rel)
report["entity_status"] = dict(collections.Counter(r.get("核验状态","") for r in ent))
report["relation_status"] = dict(collections.Counter(r.get("关联状态","") or r.get("核验状态","") for r in rel))
# 关联一致性：relation.entity_id 应能在 entity 中找到
ent_ids = {r["entity_id"] for r in ent}
rel_ent = {r["entity_id"] for r in rel}
report["relation_entity_missing"] = len(rel_ent - ent_ids)
report["relation_contact_ids"] = len({r["contact_id"] for r in rel})
report["c_list_status"] = dict(collections.Counter(r.get("核验状态","") for r in c_list))
# 编号连续性 C 清单
def seq(rows, key, prefix):
    nums = []
    for r in rows:
        m = re.match(prefix + r"(\d+)", r.get(key,"") or "")
        if m: nums.append(int(m.group(1)))
    nums.sort()
    return nums
c_seq = seq(c_list, next(iter(c_list[0].keys())), r"V25-E-")
report["c_numbering"] = {"min": c_seq[:1], "max": c_seq[-1:] if c_seq else [], "count": len(c_seq), "missing": [n for n in range(c_seq[0], c_seq[-1]+1) if n not in set(c_seq)] if c_seq else []}

# 2. 供货库
sup = load(r"04_供货能力库\supply_capability.csv")
sup_h = load(r"04_供货能力库\H_供应商及供货证据索引.csv")
report["supply_n"] = len(sup)
report["supply_status"] = dict(collections.Counter(r.get("核验状态","") or r.get("供货状态","") for r in sup))
# 禁虚构抽查：库存数量/授权/资质/履约/价格 不应出现已填实值而状态非已核验
fake_hits = []
for r in sup:
    stock = (r.get("库存数量","") or "").strip()
    auth = (r.get("授权状态","") or "").strip()
    qual = (r.get("资质状态","") or "").strip()
    price = (r.get("价格状态","") or "").strip()
    if stock and stock not in ("0","待核验","-",""):
        fake_hits.append(("stock", r.get("SKU编号") or r.get("sku_id"), stock))
report["supply_fake_stock_hits"] = fake_hits[:10]
report["supply_h_index_n"] = len(sup_h)
report["sup_cols"] = list(sup[0].keys())

# 3. 授权/审批
matrix = load(r"05_业务授权体系\I_销售授权矩阵.csv")
appr = load(r"05_业务授权体系\J_审批台账.csv")
report["matrix_n"] = len(matrix)
report["approval_status"] = dict(collections.Counter(r.get("审批状态","") for r in appr))
report["approval_cols"] = list(appr[0].keys())

# 4. 执行工具链
task = load(r"06_销售执行工具链\K_销售执行任务台账.csv")
report["task_n"] = len(task)
report["task_status"] = dict(collections.Counter(r.get("任务状态","") for r in task))
report["task_cols"] = list(task[0].keys())
t_seq = seq(task, "任务编号", r"V25-TASK-")
report["task_numbering"] = {"min": t_seq[:1], "max": t_seq[-1:] if t_seq else [], "count": len(t_seq), "missing": [n for n in range(t_seq[0], t_seq[-1]+1) if n not in set(t_seq)] if t_seq else []}

# 5. 质检
dq = load(r"07_数据质量与质检\N_数据质量报告.csv")
report["dq_n"] = len(dq)
report["dq_severity"] = dict(collections.Counter(r.get("严重级别","") or r.get("级别","") for r in dq))

# 6. 补缺/字典
gap = load(r"02_数据补缺\补缺任务台账.csv")
unit = load(r"03_单位及品类主数据\E_单位主数据.csv")
cat = load(r"03_单位及品类主数据\F_品类主数据.csv")
report["gap_n"] = len(gap)
report["gap_status"] = dict(collections.Counter(r.get("状态","") or r.get("任务状态","") for r in gap))
report["unit_n"] = len(unit); report["cat_n"] = len(cat)

print(json.dumps(report, ensure_ascii=False, indent=1))
