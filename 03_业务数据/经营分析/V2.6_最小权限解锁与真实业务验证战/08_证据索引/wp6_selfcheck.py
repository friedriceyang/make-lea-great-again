# -*- coding: utf-8 -*-
r"""
WP6 解锁进度复盘交付物自检（V2.6）
- 仅标准库；校验：文件齐备/BOM/行数/编号连续/外键溯源/枚举合法/空态口径/虚构扫描/基线哈希 0 变更。
- 输出 wp6_selfcheck.json；历史基线只读，不回写。
"""
import csv
import io
import os
import re
import json
import hashlib
import datetime
import collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
ROOT = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战")
OUT = os.path.join(ROOT, "06_解锁进度复盘")
SNAP = os.path.join(ROOT, "08_证据索引", "baseline_hash_snapshot.json")
JSON_OUT = os.path.join(ROOT, "08_证据索引", "wp6_selfcheck.json")

FILES = {
    "A": "A_V2.6解锁进度仪表数据.csv",
    "B": "B_解锁阻断分析.md",
    "C": "C_任务优先级建议.csv",
    "D": "D_下一阶段执行建议.md",
}

# 源产物预期行数（实读复算基线）
EXPECT_SRC = {
    "WP1_A": ("01_数据权限解锁", "A_数据权限申请清单.csv", 9),
    "WP1_B": ("01_数据权限解锁", "B_数据源权限状态表.csv", 10),
    "WP2_A": ("02_客户主体核验", "A_主体核验候选清单.csv", 3),
    "WP2_B": ("02_客户主体核验", "B_主体核验证据清单.csv", 27),
    "WP2_D": ("02_客户主体核验", "D_联系人关联裁决清单.csv", 10),
    "WP3_A": ("03_供货能力解锁", "A_供货验证清单.csv", 5),
    "WP3_B": ("03_供货能力解锁", "B_供货证据索引.csv", 35),
    "WP4_B": ("04_业务审批验证", "B_审批实例验证记录.csv", 5),
    "WP4_D": ("04_业务审批验证", "D_审批编号整改记录.csv", 19),
    "WP4_E": ("04_业务审批验证", "E_质检枚举整改记录.csv", 18),
    "WP5_A": ("05_销售执行闭环", "A_首个试点候选任务.csv", 1),
    "WP5_B": ("05_销售执行闭环", "B_三闸门检查表.csv", 20),
    "WP5_C": ("05_销售执行闭环", "C_销售执行任务台账.csv", 1),
    "WP5_E": ("05_销售执行闭环", "E_试点阻断清单.csv", 20),
}

checks = []
hits = []


def add(name, ok, detail):
    checks.append({"check": name, "ok": bool(ok), "detail": detail})


def read_csv(rel_dir, fn):
    fp = os.path.join(ROOT, rel_dir, fn)
    with io.open(fp, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return fp, rows


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


# 1. 文件齐备 + CSV BOM
for k, fn in FILES.items():
    fp = os.path.join(OUT, fn)
    exists = os.path.isfile(fp)
    add(f"文件存在:{fn}", exists, "缺失" if not exists else "在档")
    if exists and fn.lower().endswith(".csv"):
        with open(fp, "rb") as f:
            head = f.read(3)
        bom = head == b"\xef\xbb\xbf"
        add(f"BOM(utf-8-sig):{fn}", bom, "带 BOM" if bom else "缺 BOM")

# 2. 源产物行数复核
src_rows = {}
for key, (d, fn, exp) in EXPECT_SRC.items():
    fp, rows = read_csv(d, fn)
    src_rows[key] = rows
    add(f"源行数 {key}={exp}", len(rows) == exp, f"实际 {len(rows)} 行")

# 3. WP6 交付 CSV 行数
_, a_rows = read_csv("06_解锁进度复盘", FILES["A"])
_, c_rows = read_csv("06_解锁进度复盘", FILES["C"])
add("A 仪表数据=22 行", len(a_rows) == 22, f"实际 {len(a_rows)} 行")
add("C 优先级建议=7 行", len(c_rows) == 7, f"实际 {len(c_rows)} 行")

# 4. 编号覆盖与连续（A 表引用的 V2.6 编号须与源产物一致）
a_text = "\n".join(",".join(r.values()) for r in a_rows)
c_text = "\n".join(",".join(r.values()) for r in c_rows)

per_src = [r["权限编号"] for r in src_rows["WP1_A"]]
add("PER-V26-001~009 全覆盖", per_src == [f"PER-V26-{i:03d}" for i in range(1, 10)],
    ",".join(per_src))
for i in range(1, 10):
    add(f"A 表引用 PER-V26-{i:03d}", f"PER-V26-{i:03d}" in a_text, "")

ev_cand = [r["核验编号"] for r in src_rows["WP2_A"]]
ev_ev = [r["证据编号"] for r in src_rows["WP2_B"]]
ev_dec = [r["裁决编号"] for r in src_rows["WP2_D"]]
add("WP2 候选 EV-V26-001~003", ev_cand == ["EV-V26-001", "EV-V26-002", "EV-V26-003"], ",".join(ev_cand))
add("WP2 证据 EV-V26-004~030 连续", ev_ev == [f"EV-V26-{i:03d}" for i in range(4, 31)], f"{len(ev_ev)} 条")
add("WP2 裁决 EV-V26-031~040 连续", ev_dec == [f"EV-V26-{i:03d}" for i in range(31, 41)], f"{len(ev_dec)} 条")

sku_src = [r["V26样本编号"] for r in src_rows["WP3_A"]]
sup_src = [r["证据编号"] for r in src_rows["WP3_B"]]
add("WP3 SKU-V26-001~005", sku_src == [f"SKU-V26-{i:03d}" for i in range(1, 6)], ",".join(sku_src))
add("WP3 EV-SUP-V26-001~035 连续", sup_src == [f"EV-SUP-V26-{i:03d}" for i in range(1, 36)], f"{len(sup_src)} 条")

apr_src = [r["审批编号"] for r in src_rows["WP4_B"]]
add("WP4 APR-V26-001~005", apr_src == [f"APR-V26-{i:03d}" for i in range(1, 6)], ",".join(apr_src))

chk_src = [r["检查编号"] for r in src_rows["WP5_B"]]
blk_src = [r["阻断编号"] for r in src_rows["WP5_E"]]
add("WP5 CHK-V26-01~20 连续", chk_src == [f"CHK-V26-{i:02d}" for i in range(1, 21)], f"{len(chk_src)} 条")
add("WP5 BLK-V26-001~020 连续", blk_src == [f"BLK-V26-{i:03d}" for i in range(1, 21)], f"{len(blk_src)} 条")

task_src = src_rows["WP5_C"][0]["任务编号"]
add("WP5 任务 TASK-V26-001", task_src == "TASK-V26-001", task_src)

# 5. C 表建议编号与优先级枚举
wp6_ids = [r["建议编号"] for r in c_rows]
add("C 表 WP6-01~07 连续", wp6_ids == [f"WP6-0{i}" for i in range(1, 8)], ",".join(wp6_ids))
bad_pri = [r["建议编号"] for r in c_rows if r["建议优先级"] not in {"P1", "P2", "P3"}]
add("C 表优先级枚举 P1/P2/P3", not bad_pri, f"非法: {bad_pri}" if bad_pri else "全部合法")

# 6. 外键溯源：A 表对象编号与源台账一致；C 表关联阻断项存在于 E 表
blk_set = set(blk_src)
for r in c_rows:
    refs = re.findall(r"BLK-V26-\d{3}", r["关联阻断项"])
    missing = [x for x in refs if x not in blk_set]
    add(f"C 表 {r['建议编号']} 阻断项可溯源", not missing, f"悬空: {missing}" if missing else f"{len(refs)} 项在档")

# 7. 状态枚举合法（A 表当前状态列不出现冻结字典外档位）
VALID_TOKEN = {"阻断", "待审批", "待授权", "已授权", "待核验", "可供货", "暂不可供", "已阻断",
               "不通过", "未执行", "未发放", "阻断（能力边界）", "待裁决", "可关联待核验",
               "待映射", "不满足", "不适用", "满足", "拒绝", "已撤销", "已过期", "已执行", "执行异常"}
bad_token = []
for r in a_rows:
    s = r["当前状态"]
    # 单元格须至少含一个冻结枚举词；不得出现已废止档位（危急等）
    if not any(tok in s for tok in VALID_TOKEN):
        bad_token.append((r["对象编号"], "无合法枚举词"))
    if "危急" in s:
        bad_token.append((r["对象编号"], "废止档位:危急"))
add("A 表状态枚举合法", not bad_token, f"非法: {bad_token[:5]}" if bad_token else "全部含合法枚举词，无废止档位")

# 8. 关键口径一致性：源状态分布与 A 表汇总一致
w1c = collections.Counter(r["权限状态"] for r in src_rows["WP1_A"])
add("WP1 权限分布 阻断2/待审批1/待授权6",
    w1c == {"阻断": 2, "待审批": 1, "待授权": 6}, dict(w1c))
w2a = collections.Counter(r["核验状态"] for r in src_rows["WP2_A"])
add("WP2 候选全待核验", w2a == {"待核验": 3}, dict(w2a))
w3c = collections.Counter(r["状态"] for r in src_rows["WP3_A"])
add("WP3 样本全待核验", w3c == {"待核验": 5}, dict(w3c))
w4c = collections.Counter(r["审批状态"] for r in src_rows["WP4_B"])
add("WP4 审批全待审批", w4c == {"待审批": 5}, dict(w4c))
w5b = collections.Counter(r["结论"] for r in src_rows["WP5_B"])
add("WP5 闸门分布 满足0/不满足1/待核验11/待审批7/不适用1",
    w5b == {"待核验": 11, "待审批": 7, "不满足": 1, "不适用": 1}, dict(w5b))

# 9. 空态口径：WP5 台账执行/反馈/结果字段空态、未回填
c5 = src_rows["WP5_C"][0]
empty_cols = ["执行人员", "执行时间", "执行证据", "客户反馈", "业务结果", "复盘结论"]
not_empty = [col for col in empty_cols if c5[col].strip()]
add("WP5 台账执行/反馈/结果字段空态", not not_empty, f"非空: {not_empty}" if not_empty else "全部空态")
add("WP5 台账回填状态=未回填", c5["回填状态"] == "未回填", c5["回填状态"])

# 10. 虚构扫描（肯定性实值）：仅扫 WP6 四份交付物文本
fict_patterns = {
    "库存实值": re.compile(r"可售库存(数量)?[:：]?\s*\d+(?:\.\d+)?\s*(件|箱|包|套|个|支|盒|条|块|只|桶)"),
    "交期实值": re.compile(r"(交期|交付周期|发货周期|到货周期)[^\n,，;；]{0,8}\d+\s*(天|日|工作日)"),
    "供应商实值": re.compile(r"供应商(编号|名称)?[:：]\s*(?!待核验|无授权|待确定|内部|未)[^\s,，;；]{2,}"),
    "授权/资质编号实值": re.compile(r"(授权书编号|资质编号|认证编号|报告编号)[:：]\s*[A-Z0-9-]{4,}"),
    "成交/签约结论": re.compile(r"(已成交|签约成功|中标|已签约|获得订单)"),
    "反馈实值": re.compile(r"客户反馈[:：]\s*(?!无|留空|未触达|不得|空态)[^\s,，;；]{4,}"),
    "可供货肯定": re.compile(r"判定(为)?可供货|已具备供货能力"),
}
for fn in FILES.values():
    fp = os.path.join(OUT, fn)
    with io.open(fp, "r", encoding="utf-8-sig") as f:
        text = f.read()
    for label, pat in fict_patterns.items():
        for m in pat.finditer(text):
            hits.append({"file": fn, "type": label, "match": m.group(0)[:40]})
add("虚构扫描零命中", not hits, f"命中 {len(hits)} 处" if hits else "库存/交期/供应商/授权资质编号/成交/反馈/可供货 0 命中")

# 11. 基线哈希不变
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

# 汇总
passed = all(x["ok"] for x in checks)
summary = {
    "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
    "battle": "V2.6 WP6 解锁进度复盘",
    "deliverables": {k: FILES[k] for k in ("A", "B", "C", "D")},
    "dashboard_rows": len(a_rows),
    "priority_rows": len(c_rows),
    "status_counts": {
        "WP1_permission": dict(w1c),
        "WP2_candidate": dict(w2a),
        "WP3_sku": dict(w3c),
        "WP4_approval": dict(w4c),
        "WP5_gate": dict(w5b),
    },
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
