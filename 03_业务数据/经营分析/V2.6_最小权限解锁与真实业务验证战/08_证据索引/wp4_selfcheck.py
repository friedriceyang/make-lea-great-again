# -*- coding: utf-8 -*-
"""
WP4 审批体系真实实例验证 · 自检脚本
校验项：
1. B 表：5 条；APR-V26-001~005 连续无重复；状态/实例类型/风险枚举合规；审批人待指定；回执无虚构；
2. D 表：19 条历史编号与 V2.5 J 台账完全一致；V2.6 对应编号全为「待映射」，不混号；
3. E 表：18 行与 N 报告一一对应（18/18 全覆盖）；新级别 ∈ 冻结四档；旧值「高」2 条均归入严重；
4. 基线哈希：四份历史基线文件与 baseline_hash_snapshot.json 一致，未被回写；
5. 输出 wp4_selfcheck.json（统计与结论）。
仅标准库；utf-8-sig 读取；中文路径原始字符串。
"""
import csv
import hashlib
import io
import json
import os
import re
from collections import Counter

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V25 = os.path.join(BASE, r"V2.5_销售基础设施解锁与业务权限建设战")
ROOT = os.path.join(BASE, r"V2.6_最小权限解锁与真实业务验证战")
OUT = os.path.join(ROOT, r"04_业务审批验证")
EVI = os.path.join(ROOT, r"08_证据索引")

J_LEDGER = os.path.join(V25, r"05_业务授权体系\J_审批台账.csv")
N_REPORT = os.path.join(V25, r"07_数据质量与质检\N_数据质量报告.csv")
SNAPSHOT = os.path.join(EVI, "baseline_hash_snapshot.json")

B_CSV = os.path.join(OUT, "B_审批实例验证记录.csv")
D_CSV = os.path.join(OUT, "D_审批编号整改记录.csv")
E_CSV = os.path.join(OUT, "E_质检枚举整改记录.csv")
JSON_OUT = os.path.join(EVI, "wp4_selfcheck.json")

# 冻结枚举
APR_STATUS = {"待审批", "已授权", "拒绝", "已撤销", "已过期", "已执行", "执行异常"}
INSTANCE_TYPE = {"内部流程测试", "真实业务审批", "实际执行授权"}
RISK_LEVEL = {"低", "中", "高", "极高"}
QC_LEVEL = {"致命", "严重", "一般", "提示"}
APR_RE = re.compile(r"^APR-V26-(\d{3})$")

BASELINE_FILES = [
    r"V2.5_销售基础设施解锁与业务权限建设战\05_业务授权体系\J_审批台账.csv",
    r"V2.5_销售基础设施解锁与业务权限建设战\05_业务授权体系\I_销售授权矩阵.csv",
    r"20261127_杨炒勺经营分析中枢建设\H_数据质量检查标准\H_质检规则清单_20261127.csv",
    r"V2.5_销售基础设施解锁与业务权限建设战\07_数据质量与质检\N_数据质量报告.csv",
]


def read_csv(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    checks = []
    errors = []

    def check(name, ok, detail=""):
        checks.append({"检查项": name, "通过": bool(ok), "明细": detail})
        if not ok:
            errors.append(f"{name}: {detail}")

    # ---- B 表 ----
    b_rows = read_csv(B_CSV)
    check("B 表实例数=5", len(b_rows) == 5, f"实读 {len(b_rows)} 条")

    b_ids = [r["审批编号"] for r in b_rows]
    expected_ids = [f"APR-V26-{i:03d}" for i in range(1, 6)]
    check("B 表编号 APR-V26-001~005 连续无重复",
          b_ids == expected_ids and len(set(b_ids)) == 5,
          "编号序列: " + ";".join(b_ids))

    status_dist = Counter(r["审批状态"] for r in b_rows)
    type_dist = Counter(r["实例类型"] for r in b_rows)
    risk_dist = Counter(r["风险"] for r in b_rows)

    check("B 表审批状态枚举合规且全待审批",
          all(r["审批状态"] in APR_STATUS for r in b_rows) and status_dist.get("待审批") == 5,
          dict(status_dist))
    check("B 表实例类型枚举合规",
          all(r["实例类型"] in INSTANCE_TYPE for r in b_rows) and set(type_dist) == {"内部流程测试"},
          dict(type_dist))
    check("B 表风险等级枚举合规", all(r["风险"] in RISK_LEVEL for r in b_rows), dict(risk_dist))
    check("B 表审批人全部待指定（无虚构审批人）",
          all(r["审批人"].startswith("待指定") for r in b_rows),
          "审批人列均以「待指定」开头")
    check("B 表无虚构执行回执",
          all(r["执行回执"].startswith("无") for r in b_rows),
          "回执列均记未执行/无回执")
    check("B 表追溯列仅含历史号段或为空",
          all(not APR_RE.match(x) for r in b_rows for x in r["追溯历史编号"].split(";") if x),
          "追溯列未出现 APR-V26 新号")

    # ---- D 表 ----
    j_rows = read_csv(J_LEDGER)
    j_ids = [r["审批编号"] for r in j_rows]
    d_rows = read_csv(D_CSV)
    d_ids = [r["原编号"] for r in d_rows]
    check("D 表历史映射数=19", len(d_rows) == 19, f"实读 {len(d_rows)} 条")
    check("D 表原编号与 J 台账 19 条完全一致（顺序与集合）",
          d_ids == j_ids and set(d_ids) == set(j_ids),
          f"J 台账 {len(j_ids)} 条 / D 表 {len(d_ids)} 条")
    check("D 表 V2.6 对应编号全为待映射（不混号）",
          all(r["V2.6对应编号"] == "待映射" for r in d_rows),
          "无历史号被改写为 APR-V26 号")
    check("D 表原状态全待审批",
          all(r["原状态"] == "待审批" for r in d_rows),
          dict(Counter(r["原状态"] for r in d_rows)))

    # ---- E 表 ----
    n_rows = read_csv(N_REPORT)
    e_rows = read_csv(E_CSV)
    check("E 表整改行数=18", len(e_rows) == 18, f"实读 {len(e_rows)} 行")
    n_keys = [r["问题编号/来源"].strip() for r in n_rows]
    e_keys = [r["原问题编号"].strip() for r in e_rows]
    check("E 表 18/18 全覆盖 N 报告（一一对应）",
          sorted(e_keys) == sorted(n_keys) and len(set(e_keys)) == 18,
          f"N 报告 {len(n_keys)} 行 / E 表 {len(e_keys)} 行")
    check("E 表新级别全部 ∈ 冻结四档",
          all(r["新级别"] in QC_LEVEL for r in e_rows),
          dict(Counter(r["新级别"] for r in e_rows)))
    old_dist = Counter(r["旧级别"] for r in e_rows)
    new_dist = Counter(r["新级别"] for r in e_rows)
    check("E 表旧值「高」2 条均归入严重",
          old_dist.get("高", 0) == 2 and
          all(r["新级别"] == "严重" for r in e_rows if r["旧级别"] == "高"),
          f"旧「高」{old_dist.get('高', 0)} 条 → 严重")
    check("E 表无禁用级别残留",
          not any(r["新级别"] in {"高", "低", "中", "危急"} for r in e_rows),
          "新级别不含 高/低/中/危急")

    # ---- 基线哈希 ----
    with io.open(SNAPSHOT, "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    snap_files = snapshot["files"]
    hash_detail = {}
    hash_ok = True
    for rel in BASELINE_FILES:
        abs_path = os.path.join(BASE, rel)
        actual = sha256(abs_path)
        expected = snap_files.get(rel)
        ok = expected is not None and actual == expected
        hash_ok = hash_ok and ok
        hash_detail[rel] = {"expected": expected, "actual": actual, "unchanged": ok}
    check("四份历史基线文件哈希与快照一致（未回写）", hash_ok,
          "；".join(f"{os.path.basename(k)}={v['unchanged']}" for k, v in hash_detail.items()))

    # ---- 汇总 ----
    result = {
        "基准日": "2026-11-28",
        "WP": "WP4 审批体系真实实例验证",
        "交付文件": {
            "A 编号规则": os.path.join(OUT, "A_V2.6审批编号规则.md"),
            "B 审批实例": B_CSV,
            "C 质量检查报告": os.path.join(OUT, "C_审批质量检查报告.md"),
            "D 编号整改记录": D_CSV,
            "E 质检枚举整改": E_CSV,
            "F 流程实测结果": os.path.join(OUT, "F_审批流程实测结果.md"),
        },
        "B 表行数": len(b_rows),
        "B 表审批状态分布": dict(status_dist),
        "B 表实例类型分布": dict(type_dist),
        "B 表风险分布": dict(risk_dist),
        "D 表映射行数": len(d_rows),
        "D 表历史编号覆盖": f"{len(d_ids)}/19",
        "E 表整改行数": len(e_rows),
        "E 表旧级别分布": dict(old_dist),
        "E 表新级别分布": dict(new_dist),
        "基线哈希核验": hash_detail,
        "自检项": checks,
        "结论": "通过" if not errors else "未通过",
        "错误": errors,
    }

    with io.open(JSON_OUT, "w", encoding="utf-8", newline="") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("结论:", result["结论"])
    print("B 表:", len(b_rows), "条；状态分布:", dict(status_dist))
    print("D 表:", len(d_rows), "条；E 表:", len(e_rows), "行")
    print("旧级别分布:", dict(old_dist))
    print("新级别分布:", dict(new_dist))
    if errors:
        print("错误:", errors)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
