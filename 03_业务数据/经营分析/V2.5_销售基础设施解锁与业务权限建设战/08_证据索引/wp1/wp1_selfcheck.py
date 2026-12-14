# -*- coding: utf-8 -*-
"""V2.5 WP1 自检：csv.DictReader 实读产物；BOM/表头/行数/编号唯一/枚举/计数锚点对账。"""
import csv, io, os, re, json, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表")
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(V25, "01_客户主体主数据")

SPEC_HEADERS = {
    "customer_entity.csv": ["entity_id", "主体名称", "主体性质", "主体标识类型", "主体标识号", "主体来源",
        "核验状态", "核验依据", "核验时间", "核验人员", "关联联系人", "关联渠道",
        "关联历史订单数", "关联历史订单金额", "风险状态", "备注"],
    "customer_contact_relation.csv": ["contact_id", "entity_id", "关联依据", "关联状态", "来源渠道", "核验状态", "核验时间", "备注"],
    "C_客户主体核验清单.csv": ["核验编号", "contact_id", "暂定名称", "渠道", "核验项", "现状证据", "核验结论",
        "阻断或疑点", "补证要求", "责任岗位", "证据索引"],
    "归并裁决清单.csv": ["组编号", "接触名称", "涉及contact_id清单", "记录数", "疑似类型", "区分证据现状",
        "裁决结论", "待补证据", "责任岗位", "备注"],
}
STATUS4 = {"已核验", "待核验", "无法核验", "已阻断"}
REL_STATUS = {"已关联", "待关联", "存疑", "已阻断"}
MG_VERDICT = {"待裁决", "存疑", "不得归并"}
MG_TYPE = {"同名", "同号", "跨渠道", "掩码"}

def read_csv(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def has_bom(p):
    with open(p, "rb") as f:
        return f.read(3) == b"\xef\xbb\xbf"

checks = []
def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})

# ---- 读产物 ----
out = {}
for fn in SPEC_HEADERS:
    p = os.path.join(OUT, fn)
    out[fn] = read_csv(p)
    check(f"{fn} BOM(utf-8-sig)", has_bom(p))
    check(f"{fn} 表头与规格一致", list(out[fn][0].keys()) == SPEC_HEADERS[fn],
          f"actual={list(out[fn][0].keys())}")

ent, rel, clist, mg = (out["customer_entity.csv"], out["customer_contact_relation.csv"],
                       out["C_客户主体核验清单.csv"], out["归并裁决清单.csv"])

check("entity 行数=4819", len(ent) == 4819, str(len(ent)))
check("relation 行数=4819", len(rel) == 4819, str(len(rel)))

# 编号唯一
ent_ids = [r["entity_id"] for r in ent]
check("entity_id 无重复", len(set(ent_ids)) == len(ent_ids))
rel_ids = [r["contact_id"] for r in rel]
check("relation contact_id 无重复", len(set(rel_ids)) == len(rel_ids))
cl_ids = [r["核验编号"] for r in clist]
check("核验编号无重复且连续", len(set(cl_ids)) == len(cl_ids) and cl_ids[0] == "V25-E-001"
      and cl_ids[-1] == f"V25-E-{len(clist):03d}")
mg_ids = [r["组编号"] for r in mg]
check("归并组编号无重复且连续", len(set(mg_ids)) == len(mg_ids) and mg_ids[0] == "V25-MG-001"
      and mg_ids[-1] == f"V25-MG-{len(mg):03d}")

# 枚举合法
check("entity 核验状态枚举合法", all(r["核验状态"] in STATUS4 for r in ent))
check("relation 关联状态枚举合法", all(r["关联状态"] in REL_STATUS for r in rel))
check("relation 核验状态枚举合法", all(r["核验状态"] in STATUS4 for r in rel))
check("C清单 核验结论枚举合法", all(r["核验结论"] in STATUS4 for r in clist))
check("归并 裁决结论枚举合法", all(r["裁决结论"] in MG_VERDICT for r in mg))
check("归并 疑似类型枚举合法", all(r["疑似类型"] in MG_TYPE for r in mg))

# entity↔relation 关联一致
rel_map = {r["contact_id"]: r["entity_id"] for r in rel}
check("relation.entity_id 与 entity 一一对应",
      all(rel_map[r["关联联系人"]] == r["entity_id"] for r in ent))
check("entity 编号规则 ENT-PROV-<cust_id>",
      all(r["entity_id"] == f"ENT-PROV-{r['关联联系人']}" for r in ent))

# 空值红线：标识号/类型留空；性质=待核验
check("主体标识号无推测值（全空）", all(r["主体标识号"] == "" for r in ent))
check("主体标识类型全空", all(r["主体标识类型"] == "" for r in ent))
check("主体性质全为待核验", all(r["主体性质"] == "待核验" for r in ent))

# ---- 底座复算对账 ----
dim = read_csv(os.path.join(V21, "dim_customer.csv"))
order = read_csv(os.path.join(V21, "fact_order.csv"))
line = read_csv(os.path.join(V21, "fact_order_line.csv"))
check("底座 dim_customer=4819", len(dim) == 4819, str(len(dim)))

mask_base = [r["cust_id"] for r in dim if ("*" in r["cust_short_name"] or "掩码" in r["cust_short_name"] or "占位" in r["cust_short_name"])]
nm = collections.Counter(r["cust_name"] for r in dim)
dup_groups = {k: v for k, v in nm.items() if v > 1}
dup_members = sum(v for v in dup_groups.values())
valid = [o for o in order if o["deliver_status"] != "已取消"]
valid_amt = round(sum(float(o["order_amt"] or 0) for o in valid), 2)
check("底座掩码电话=322", len(mask_base) == 322, str(len(mask_base)))
check("底座重名组=568", len(dup_groups) == 568, str(len(dup_groups)))
check("底座重名成员=4112", dup_members == 4112, str(dup_members))
check("底座有效订单=6834", len(valid) == 6834, str(len(valid)))
check("底座有效金额=42179813.42", valid_amt == 42179813.42, str(valid_amt))

# entity 订单数/金额与底座复算一致
agg_n = collections.Counter(o["cust_id"] for o in valid)
agg_amt = collections.defaultdict(float)
for o in valid:
    agg_amt[o["cust_id"]] += float(o["order_amt"] or 0)
mismatch = []
for r in ent:
    cid = r["关联联系人"]
    if int(r["关联历史订单数"]) != agg_n[cid] or abs(float(r["关联历史订单金额"]) - round(agg_amt[cid], 2)) > 0.005:
        mismatch.append(cid)
check("entity 订单数/金额按有效口径复算一致", not mismatch, f"mismatch={len(mismatch)}")
check("entity 订单数合计=6834", sum(int(r["关联历史订单数"]) for r in ent) == 6834)
check("entity 金额合计=42179813.42", round(sum(float(r["关联历史订单金额"]) for r in ent), 2) == valid_amt)

# 风险标签计数对账
tag_dist = collections.Counter(t for r in ent for t in r["风险状态"].split("；") if t)
check("重名标签=4112", tag_dist["重名"] == 4112, str(tag_dist["重名"]))
check("掩码电话标签=322", tag_dist["掩码电话"] == 322, str(tag_dist["掩码电话"]))
line_orders = {r["order_id"] for r in line}
no_line = {o["cust_id"] for o in valid if o["order_id"] not in line_orders}
has_line = {o["cust_id"] for o in valid if o["order_id"] in line_orders}
all_no_line = no_line - has_line
check("无明细标签=640", tag_dist["无明细"] == len(all_no_line) == 640,
      f"tag={tag_dist['无明细']} base={len(all_no_line)}")

# 归并清单类型对账
mg_type = collections.Counter(r["疑似类型"] for r in mg)
check("归并 同名组=568", mg_type["同名"] == 568, str(mg_type["同名"]))
check("归并 掩码记录=322", mg_type["掩码"] == 322, str(mg_type["掩码"]))
check("归并 同号组=9", mg_type["同号"] == 9, str(mg_type["同号"]))

# C 清单：10 户 × 9 核验项 + 6 分组
ten = ["CUST-V2-0001", "CUST-V2-0002", "CUST-V2-0057", "CUST-V2-0177", "CUST-V2-0052",
       "CUST-V2-0042", "CUST-V2-0110", "CUST-V2-0027", "CUST-V2-0126", "CUST-V2-0092"]
ten_rows = [r for r in clist if r["contact_id"] in ten]
check("C清单 10户逐户核验项=90", len(ten_rows) == 90, str(len(ten_rows)))
per_cust = collections.Counter(r["contact_id"] for r in ten_rows)
check("10户每户9项", all(per_cust[c] == 9 for c in ten), dict(per_cust))
group_rows = [r for r in clist if r["contact_id"].startswith("GRP-")]
check("C清单 分组行=6", len(group_rows) == 6, str(len(group_rows)))
items = {r["核验项"] for r in ten_rows}
expect_items = {"主体名称", "主体性质", "联系人与主体关系", "编号一致性", "历史订单归属",
                "联系方式来源", "联系方式使用权限", "数据来源", "数据质量"}
check("核验项覆盖 V2.4 B 口径 9 项", items == expect_items, str(items))

# 状态计数
status_count = collections.Counter(r["核验状态"] for r in ent)
receipt = {
    "base_date": "2026-11-28",
    "entity_rows": len(ent), "relation_rows": len(rel),
    "c_list_rows": len(clist), "merge_rows": len(mg),
    "entity_status": dict(status_count),
    "relation_status": dict(collections.Counter(r["核验状态"] for r in rel)),
    "c_conclusion": dict(collections.Counter(r["核验结论"] for r in clist)),
    "merge_verdict": dict(collections.Counter(r["裁决结论"] for r in mg)),
    "merge_type": dict(mg_type),
    "tag_dist": dict(tag_dist),
    "valid_orders": len(valid), "valid_amount": valid_amt,
    "output_files": {fn: os.path.join(OUT, fn) for fn in SPEC_HEADERS},
}

# 未回写只读基线：产物目录仅在 V2.5 下；本脚本/生成脚本只读 V2.1~V2.4
base_dirs = [os.path.join(BASE, x) for x in ["V2.1_单源真实订单数据接入突破战",
    "V2.2_真实经营诊断与增长作战战役", "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战"]]
receipt["base_dirs_readonly"] = base_dirs
receipt["all_checks_ok"] = all(c["ok"] for c in checks)
receipt["checks"] = checks

with io.open(os.path.join(V25, "08_证据索引", "wp1", "wp1_selfcheck.json"), "w", encoding="utf-8") as f:
    json.dump(receipt, f, ensure_ascii=False, indent=1)

print("=== WP1 自检回执 ===")
for c in checks:
    print(("PASS" if c["ok"] else "FAIL"), c["check"], c["detail"])
print("\nALL OK:", receipt["all_checks_ok"])
print(json.dumps({k: receipt[k] for k in ["entity_rows", "relation_rows", "c_list_rows", "merge_rows",
      "entity_status", "c_conclusion", "merge_verdict", "merge_type", "valid_orders", "valid_amount"]},
      ensure_ascii=False, indent=1))
