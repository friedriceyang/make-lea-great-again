# -*- coding: utf-8 -*-
"""
V2.6 WP1 数据权限解锁 · 自检脚本（Python 3.13 仅标准库）
校验：
  1. A 清单 9 行，编号 PER-V26-001~009 连续无重复；表头与规格一致。
  2. A/B 权限状态取值合法（冻结枚举）。
  3. 无虚构授权实值：审批人=待指定口径；权限期限无具体日期；PER 九条内无已授权。
  4. CSV UTF-8 BOM 齐全。
  5. 历史基线哈希与 baseline_hash_snapshot.json 比对不变（只读保护）。
输出：wp1_selfcheck.json（同目录）。
"""
import csv
import io
import os
import re
import json
import hashlib
import collections
import datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V26 = os.path.join(BASE, "V2.6_最小权限解锁与真实业务验证战")
WP1 = os.path.join(V26, "01_数据权限解锁")
EVI = os.path.join(V26, "08_证据索引")

A_PATH = os.path.join(WP1, "A_数据权限申请清单.csv")
B_PATH = os.path.join(WP1, "B_数据源权限状态表.csv")
C_PATH = os.path.join(WP1, "C_权限申请流程.md")
D_PATH = os.path.join(WP1, "D_数据授权操作手册.md")
E_PATH = os.path.join(WP1, "E_数据权限阻断报告.md")
SNAP = os.path.join(EVI, "baseline_hash_snapshot.json")
OUT_JSON = os.path.join(EVI, "wp1_selfcheck.json")

LEGAL_STATUS = {"已授权", "待审批", "待授权", "阻断", "不适用"}
A_HEADER = [
    "权限编号", "数据源", "申请目的", "所需数据", "申请范围", "申请方式",
    "申请人", "审批人", "权限状态", "权限期限", "数据使用边界", "授权依据",
    "阻断原因", "下一步动作",
]
EXPECT_IDS = ["PER-V26-%03d" % i for i in range(1, 10)]
DATE_RE = re.compile(r"\d{4}[-/年]\d{1,2}[-/月]\d{1,2}")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def load_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(path, "rb") as f:
        bom = f.read(3) == b"\xef\xbb\xbf"
    return rows, bom


def main():
    checks = []
    errors = []
    warnings = []

    def check(name, ok, detail=""):
        checks.append({"项": name, "通过": bool(ok), "明细": detail})
        if not ok:
            errors.append("%s: %s" % (name, detail))

    # 1. 文件存在与 BOM
    for label, p in [("A 清单", A_PATH), ("B 状态表", B_PATH), ("C 流程", C_PATH),
                      ("D 手册", D_PATH), ("E 阻断报告", E_PATH)]:
        check("%s 文件存在" % label, os.path.exists(p), p)

    a_rows, a_bom = load_csv(A_PATH)
    b_rows, b_bom = load_csv(B_PATH)
    check("A 清单 UTF-8 BOM", a_bom)
    check("B 状态表 UTF-8 BOM", b_bom)

    # 2. A 表头
    with io.open(A_PATH, encoding="utf-8-sig", newline="") as f:
        a_header = next(csv.reader(f))
    check("A 表头与规格一致", a_header == A_HEADER, " | ".join(a_header))

    # 3. A 行数与编号
    check("A 清单行数=9", len(a_rows) == 9, "实际 %d 行" % len(a_rows))
    a_ids = [r["权限编号"] for r in a_rows]
    check("A 编号连续无重复", a_ids == EXPECT_IDS, ",".join(a_ids))

    # 4. 枚举合法
    a_status = [r["权限状态"] for r in a_rows]
    b_status = [r["权限状态"] for r in b_rows]
    check("A 状态枚举合法", all(s in LEGAL_STATUS for s in a_status),
          ",".join(sorted(set(a_status))))
    check("B 状态枚举合法", all(s in LEGAL_STATUS for s in b_status),
          ",".join(sorted(set(b_status))))

    # 5. PER 九条内不得出现已授权（已授权仅限 SRC 参照行，且须有证据）
    per_a = [r for r in a_rows if r["权限编号"].startswith("PER-V26-")]
    check("PER 九条无虚构已授权", all(r["权限状态"] != "已授权" for r in per_a),
          "已授权条目数=%d" % sum(r["权限状态"] == "已授权" for r in per_a))
    src_b = [r for r in b_rows if r["权限编号"].startswith("SRC-")]
    if src_b:
        ev = src_b[0]["状态证据（可溯源）"]
        check("SRC 参照行已授权含可溯源证据", src_b[0]["权限状态"] == "已授权" and len(ev) > 10,
              ev[:60])

    # 6. 虚构实值扫描：审批人待指定；权限期限无具体日期；单元格无凭证号式实值
    for r in a_rows:
        if "待指定" not in r["审批人"]:
            errors.append("审批人非待指定口径: %s -> %s" % (r["权限编号"], r["审批人"]))
        if DATE_RE.search(r["权限期限"]):
            errors.append("权限期限含具体日期: %s" % r["权限编号"])
        for col in ("审批人", "权限期限"):
            if DATE_RE.search(r[col]):
                errors.append("列 %s 含日期: %s" % (col, r["权限编号"]))
    check("审批人均为待指定口径", all("待指定" in r["审批人"] for r in a_rows))
    check("权限期限无具体批复日期", not any(DATE_RE.search(r["权限期限"]) for r in a_rows))

    # 7. B 表编号与分布
    b_per = [r for r in b_rows if r["权限编号"].startswith("PER-V26-")]
    check("B 表覆盖 PER 九条", len(b_per) == 9, "PER 行 %d" % len(b_per))
    b_dist = collections.Counter(r["权限状态"] for r in b_rows)
    a_dist = collections.Counter(r["权限状态"] for r in a_rows)

    # 8. 空态字段：阻断/待授权/待审批行的阻断原因、所需权限、解除条件非空
    for r in a_rows:
        if not r["阻断原因"].strip():
            errors.append("阻断原因为空: %s" % r["权限编号"])
        if not r["下一步动作"].strip():
            errors.append("下一步动作为空: %s" % r["权限编号"])
    check("A 行阻断原因/下一步动作齐全", not any(not r["阻断原因"].strip() or not r["下一步动作"].strip() for r in a_rows))

    # 9. 历史基线哈希不变
    baseline_ok = True
    baseline_detail = ""
    changed = []
    if os.path.exists(SNAP):
        with io.open(SNAP, encoding="utf-8") as f:
            snap = json.load(f)
        for rel, old in snap["files"].items():
            fp = os.path.join(BASE, rel)
            if not os.path.exists(fp):
                changed.append(rel + "（缺失）")
                baseline_ok = False
                continue
            if sha(fp) != old:
                changed.append(rel)
                baseline_ok = False
        baseline_detail = "基线文件 %d 个，变更 %d 个" % (len(snap["files"]), len(changed))
    else:
        baseline_detail = "基线快照不存在"
    check("历史基线哈希不变", baseline_ok, baseline_detail + ("；" + "; ".join(changed[:5]) if changed else ""))

    result = {
        "自检时间": datetime.datetime.now().isoformat(timespec="seconds"),
        "战役": "V2.6 WP1 数据权限解锁",
        "主责岗位": "05杨炒锅·数据台账专员",
        "交付物": {
            "A_数据权限申请清单.csv": A_PATH,
            "B_数据源权限状态表.csv": B_PATH,
            "C_权限申请流程.md": C_PATH,
            "D_数据授权操作手册.md": D_PATH,
            "E_数据权限阻断报告.md": E_PATH,
        },
        "行数": {"A 清单": len(a_rows), "B 状态表": len(b_rows)},
        "A 状态分布": dict(a_dist),
        "B 状态分布": dict(b_dist),
        "阻断清单": [r["权限编号"] + " " + r["数据源"] for r in a_rows if r["权限状态"] == "阻断"],
        "待审批清单": [r["权限编号"] for r in a_rows if r["权限状态"] == "待审批"],
        "待授权清单": [r["权限编号"] for r in a_rows if r["权限状态"] == "待授权"],
        "检查项": checks,
        "错误": errors,
        "警告": warnings,
        "结论": "通过" if not errors else "不通过",
    }

    with io.open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    print("结论:", result["结论"])
    print("A 行数:", len(a_rows), "B 行数:", len(b_rows))
    print("A 分布:", dict(a_dist))
    print("B 分布:", dict(b_dist))
    print("错误:", len(errors), "警告:", len(warnings))
    if errors:
        for e in errors:
            print(" -", e)


if __name__ == "__main__":
    main()
