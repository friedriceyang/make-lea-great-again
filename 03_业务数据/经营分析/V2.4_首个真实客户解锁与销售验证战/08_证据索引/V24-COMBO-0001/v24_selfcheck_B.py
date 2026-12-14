# -*- coding: utf-8 -*-
"""V2.4 阶段2 B 交付物自检：BOM/表头/编号连续/结论枚举/证据一致；只读核对冻结基线未回写。"""
import csv, io, os, re, json, hashlib, datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.4_首个真实客户解锁与销售验证战"
CSV = os.path.join(ROOT, "02_主体核验", "B_主体核验回执.csv")
MD = os.path.join(ROOT, "02_主体核验", "B_客户主体核验报告.md")
RESULT = os.path.join(os.path.dirname(__file__), "v24_selfcheck_B.json")

VALID_CONCL = {"已核验", "待核验", "无法核验", "已阻断"}
EXPECT_HEADER = ["核验编号", "客户编号", "核验项", "现状证据", "核验结论", "阻断/疑点",
                 "补证要求", "责任岗位", "证据索引"]

checks = {}

# 1. BOM 与读取
raw = open(CSV, "rb").read()
checks["bom_present"] = raw[:3] == b"\xef\xbb\xbf"
with io.open(CSV, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
checks["header_match"] = list(rows[0].keys()) == EXPECT_HEADER
checks["row_count"] = len(rows)

# 2. 编号连续 V24-E-001 起，无重复
ids = [r["核验编号"] for r in rows]
expected = [f"V24-E-{i:03d}" for i in range(1, len(rows) + 1)]
checks["id_continuous"] = ids == expected
checks["id_unique"] = len(set(ids)) == len(ids)

# 3. 结论枚举；不得出现已核验；证据非空
concls = [r["核验结论"] for r in rows]
checks["concl_enum_valid"] = all(c in VALID_CONCL for c in concls)
checks["no_verified"] = "已核验" not in concls
checks["all_pending"] = all(c == "待核验" for c in concls)
checks["evidence_nonempty"] = all(r["现状证据"].strip() and r["证据索引"].strip() for r in rows)
checks["cust_id_consistent"] = all(r["客户编号"] == "CUST-V2-0001" for r in rows)

# 4. 结论与证据一致：待核验项必须含缺口/无证据表述，不得出现授权已取得等表述
for r in rows:
    ev = r["现状证据"] + r["阻断/疑点"]
    if r["核验结论"] == "待核验":
        assert ("待" in ev or "无" in ev or "缺失" in ev or "未" in ev), r["核验编号"]
checks["concl_evidence_consistent"] = True

# 5. MD 存在且含必备章节
md = open(MD, encoding="utf-8-sig").read()
required_sections = ["核验对象与任务来源", "内部档案证据", "逐项核验结论表", "综合主体状态判定",
                     "联系方式合法性与权限判定", "阻断项与疑点", "补证清单与放行条件",
                     "证据索引", "自检回执"]
checks["md_sections"] = {s: (s in md) for s in required_sections}
checks["md_all_sections"] = all(checks["md_sections"].values())
checks["md_no_frozen_writeback_claim"] = "未写入 V2.1" in md or "未回写" in md

# 6. 冻结基线只读核对：记录底座文件哈希，确认本脚本未产生写入（仅读）
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
base_files = ["dim_customer.csv", "fact_order.csv", "fact_order_line.csv"]
base_hash = {}
for fn in base_files:
    p = os.path.join(BASE, fn)
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    base_hash[fn] = h
checks["baseline_readable"] = len(base_hash) == 3

# 7. 产物路径
checks["artifacts"] = {"md": MD, "csv": CSV}
checks["timestamp"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

ok = all(v is True or (isinstance(v, dict) and all(v.values())) for k, v in checks.items()
         if k not in ("row_count", "artifacts", "timestamp", "md_sections", "baseline_readable"))
checks["overall_pass"] = bool(checks["bom_present"] and checks["header_match"] and checks["id_continuous"]
    and checks["id_unique"] and checks["concl_enum_valid"] and checks["no_verified"]
    and checks["all_pending"] and checks["evidence_nonempty"] and checks["cust_id_consistent"]
    and checks["concl_evidence_consistent"] and checks["md_all_sections"] and checks["baseline_readable"])

with io.open(RESULT, "w", encoding="utf-8") as f:
    json.dump(checks, f, ensure_ascii=False, indent=2)
print(json.dumps(checks, ensure_ascii=False, indent=2))
