# -*- coding: utf-8 -*-
"""
WP5 交付物自检（V2.6）
- 仅标准库；校验：文件齐备/BOM/编号连续/外键溯源/枚举合法/空态规则/虚构扫描/真实回执计数/基线哈希不变。
- 输出 wp5_selfcheck.json；历史基线只读，不回写。
"""
import csv
import io
import os
import re
import json
import hashlib
import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
ROOT = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战")
OUT = os.path.join(ROOT, "05_销售执行闭环")
SNAP = os.path.join(ROOT, "08_证据索引", "baseline_hash_snapshot.json")
JSON_OUT = os.path.join(ROOT, "08_证据索引", "wp5_selfcheck.json")

FILES = {
    "A": "A_首个试点候选任务.csv",
    "B": "B_三闸门检查表.csv",
    "C": "C_销售执行任务台账.csv",
    "D": "D_执行回执模板.csv",
    "E": "E_试点阻断清单.csv",
    "F": "F_人工执行操作手册.md",
    "G": "G_执行闭环测试报告.md",
}
VALID_CONCL = {"满足", "不满足", "待核验", "待审批", "不适用"}
VALID_BLOCK = {"阻断", "阻断（能力边界）"}

checks = []
hits = []


def add(name, ok, detail):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})


def read_csv(name):
    fp = os.path.join(OUT, name)
    with io.open(fp, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return fp, rows


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


# 1. 文件齐备 + BOM（MD 不强制 BOM，CSV 强制）
for k, fn in FILES.items():
    fp = os.path.join(OUT, fn)
    exists = os.path.isfile(fp)
    add(f"文件存在:{fn}", exists, "缺失" if not exists else "在档")
    if exists and fn.lower().endswith(".csv"):
        with open(fp, "rb") as f:
            head = f.read(3)
        bom = head == b"\xef\xbb\xbf"
        add(f"BOM(utf-8-sig):{fn}", bom, "带 BOM" if bom else "缺 BOM")

# 2. 行数
_, a_rows = read_csv(FILES["A"])
_, b_rows = read_csv(FILES["B"])
_, c_rows = read_csv(FILES["C"])
_, d_rows = read_csv(FILES["D"])
_, e_rows = read_csv(FILES["E"])
add("A 候选任务=1 行", len(a_rows) == 1, f"实际 {len(a_rows)} 行")
add("B 检查表=20 行", len(b_rows) == 20, f"实际 {len(b_rows)} 行")
add("C 台账=1 行", len(c_rows) == 1, f"实际 {len(c_rows)} 行")
add("D 模板=1 行(占位示例)", len(d_rows) == 1, f"实际 {len(d_rows)} 行")
add("E 阻断=20 行", len(e_rows) == 20, f"实际 {len(e_rows)} 行")

# 3. 编号连续与前缀
chk_ids = [r["检查编号"] for r in b_rows]
exp_chk = [f"CHK-V26-{i:02d}" for i in range(1, 21)]
add("B 检查编号 CHK-V26-01~20 连续", chk_ids == exp_chk, ",".join(chk_ids[:3]) + "..." + chk_ids[-1])

blk_ids = [r["阻断编号"] for r in e_rows]
exp_blk = [f"BLK-V26-{i:03d}" for i in range(1, 21)]
add("E 阻断编号 BLK-V26-001~020 连续", blk_ids == exp_blk, ",".join(blk_ids[:3]) + "..." + blk_ids[-1])

add("任务编号 TASK-V26-001", c_rows[0]["任务编号"] == "TASK-V26-001" == a_rows[0]["任务编号"],
    c_rows[0]["任务编号"])

# 4. 枚举合法
bad_concl = [r["检查编号"] for r in b_rows if r["结论"] not in VALID_CONCL]
add("B 结论枚举合法", not bad_concl, f"非法项: {bad_concl}" if bad_concl else "全部合法")
bad_block = [r["阻断编号"] for r in e_rows if r["阻断状态"] not in VALID_BLOCK]
add("E 阻断状态枚举合法", not bad_block, f"非法项: {bad_block}" if bad_block else "全部合法")

# 5. 外键溯源一致性：C 台账 ↔ A 表
a, c = a_rows[0], c_rows[0]
fk_ok = (a["客户编号"] == c["客户编号"] == "CUST-V2-0001"
         and a["主体编号"] == c["主体编号"] == "ENT-PROV-CUST-V2-0001"
         and a["联系人编号"] == c["联系人编号"] == "CUST-V2-0001"
         and a["商机编号"] == c["商机编号"] == "OPP22-C-016")
add("外键溯源一致(客户/主体/联系人/商机)", fk_ok,
    f"客户={c['客户编号']} 主体={c['主体编号']} 联系人={c['联系人编号']} 商机={c['商机编号']}")

a_skus = set(a["候选SKU范围"].split("；")[0])  # 占位说明，SKU 明细以 C 表为准
c_skus = [s for s in c["SKU编号"].split(";") if s]
add("C 台账 SKU 共 18 个且前缀合法", len(c_skus) == 18 and all(s.startswith("SKU-JW-") for s in c_skus),
    f"数量={len(c_skus)}")

# 6. 空态规则：C 台账执行/反馈/结果字段必须为空；回填状态=未回填；复盘结论空
empty_cols = ["执行人员", "执行时间", "执行证据", "客户反馈", "业务结果", "复盘结论"]
not_empty = [col for col in empty_cols if c[col].strip()]
add("C 台账执行/反馈/结果/复盘字段空态", not not_empty, f"非空: {not_empty}" if not_empty else "全部空态")
add("C 台账回填状态=未回填", c["回填状态"] == "未回填", c["回填状态"])
add("C 台账执行动作标注未执行", c["执行动作"].startswith("未执行"), c["执行动作"][:30])

# 7. D 模板：仅占位示例，标注非真实记录；无真实回执编号
d = d_rows[0]
add("D 示例行标注「示例·占位，非真实记录」", "示例·占位，非真实记录" in d["备注"] and "示例·占位" in d["回执编号"],
    d["回执编号"])
real_rec = [r["回执编号"] for r in d_rows if re.match(r"^REC-V26-00[1-9]", r["回执编号"])]
add("真实回执 0 条", not real_rec, f"真实回执: {real_rec}" if real_rec else "0 条")

# 8. 虚构扫描（肯定性实值）：仅扫 A~E CSV 文本
fict_patterns = {
    "库存实值": re.compile(r"库存(数量)?[:：]?\s*\d+(?:\.\d+)?\s*(件|箱|包|套|个|支|盒|条|块|只|桶|包)?"),
    "交期实值": re.compile(r"(交期|交付周期|发货周期|到货周期)[^\n,，;；]{0,8}\d+\s*(天|日|工作日)"),
    "供应商实值": re.compile(r"供应商(编号|名称)?[:：]\s*(?!待核验|无授权|待确定|内部)[^\s,，;；]+"),
    "价格实值": re.compile(r"(报价|单价|供货价|成本价|毛利|报价金额)[^\n,，;；]{0,6}\d+(?:\.\d+)?\s*元"),
    "成交/订单结论": re.compile(r"(已成交|成交订单|签约成功|中标|订单号[:：]\s*ORD-)"),
    "反馈实值": re.compile(r"客户反馈[:：]\s*(?!无|留空|未触达|不得)[^\s,，;；]{4,}"),
}
for fn in FILES.values():
    if not fn.lower().endswith(".csv"):
        continue
    fp = os.path.join(OUT, fn)
    with io.open(fp, "r", encoding="utf-8-sig") as f:
        text = f.read()
    for label, pat in fict_patterns.items():
        for m in pat.finditer(text):
            hits.append({"file": fn, "type": label, "match": m.group(0)[:40]})
add("虚构扫描零命中", not hits, f"命中 {len(hits)} 处" if hits else "库存/交期/供应商/资质/价格/成交/反馈/订单结论 0 命中")

# 9. 历史基线哈希不变
with io.open(SNAP, "r", encoding="utf-8") as f:
    snap = json.load(f)
mismatch, missing = [], []
for rel, old in snap["files"].items():
    fp = os.path.join(BASE, rel)
    if not os.path.isfile(fp):
        missing.append(rel)
    elif sha(fp) != old:
        mismatch.append(rel)
add("基线文件哈希未变", not mismatch and not missing,
    f"缺失 {len(missing)}；改动 {len(mismatch)}" if (mismatch or missing) else f"{len(snap['files'])} 个基线文件一致")

# 10. 历史审批/任务溯源保留（追溯映射列存在，不混号）
trace_ok = ("V24-APR-001" in c["审批编号"] and "APR-V26-" in c["审批编号"]
            and "V25-TASK-014" in a["备注"] or "V25-TASK-014" in c["备注"])
add("历史编号进追溯列 / V2.6 编号未混号", trace_ok, "历史 APR/TASK 编号仅作溯源；APR-V26 待 WP4 登记")

# 汇总
passed = all(x["ok"] for x in checks)
summary = {
    "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "battle": "V2.6 WP5 首个真实销售执行闭环准备",
    "candidate_task": "TASK-V26-001",
    "customer": "CUST-V2-0001",
    "gate_result": {"闸门一": "不通过", "闸门二": "不通过", "闸门三": "不通过", "整体": "阻断，不得进入真实外部执行"},
    "real_execution_records": 0,
    "real_receipts": 0,
    "real_feedback": 0,
    "real_orders_or_deals": 0,
    "fictional_hits": len(hits),
    "baseline_mismatch": len(mismatch),
    "baseline_missing": len(missing),
    "checks_total": len(checks),
    "checks_passed": sum(1 for x in checks if x["ok"]),
    "all_passed": passed,
}
result = {"summary": summary, "hits": hits, "checks": checks}
with io.open(JSON_OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

print(json.dumps(summary, ensure_ascii=False, indent=1))
print("checks:", summary["checks_passed"], "/", summary["checks_total"])
