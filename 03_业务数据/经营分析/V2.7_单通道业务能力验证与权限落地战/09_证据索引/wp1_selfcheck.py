# -*- coding: utf-8 -*-
"""
V2.7 WP1 G采通单通道能力验证 · 自检脚本（Python 3.13 仅标准库）
校验：
  1. A-F 六份交付物存在；B/C/D/E CSV 带 UTF-8 BOM；表头与规格一致。
  2. 行数：B 22 / C 6 / D 9 / E 13；E 编号 PER-V27-001~013 连续无重复。
  3. 类别/边界项枚举合法；B 分布 已入库只读复算 6 / 会话内只读 4 / 不可用 12。
  4. 无虚构后台实值：E 无「已授权」；无库存数/交期/供应商/资质编号/成本价格等肯定性实值。
  5. 本地快照复算锚点与 V2.6 登记一致。
  6. 历史基线 386 文件哈希 0 变更。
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
V27 = os.path.join(BASE, "V2.7_单通道业务能力验证与权限落地战")
WP1 = os.path.join(V27, "01_G采通权限验证")
EVI = os.path.join(V27, "09_证据索引")

FILES = {
    "A 报告": os.path.join(WP1, "A_G采通权限能力验证报告.md"),
    "B 功能清单": os.path.join(WP1, "B_真实可用功能清单.csv"),
    "C 边界清单": os.path.join(WP1, "C_权限边界清单.csv"),
    "D 证据索引": os.path.join(WP1, "D_数据来源与证据索引.csv"),
    "E 阻断清单": os.path.join(WP1, "E_能力限制与阻断清单.csv"),
    "F 操作手册": os.path.join(WP1, "F_操作手册.md"),
}

B_HEADER = ["功能编号", "功能项", "类别", "权限依据", "证据位置", "备注"]
C_HEADER = ["边界编号", "边界项", "现状", "依据", "风险"]
D_HEADER = ["证据编号", "数据域", "来源系统/档案", "本地快照路径", "获取时间口径", "证据状态"]
E_HEADER = ["编号", "限制/阻断项", "类别", "原因", "所需权限", "解除条件", "责任岗位"]

LEGAL_B_CAT = {"已入库只读复算", "会话内只读", "不可用"}
LEGAL_C_SCOPE = {"可见范围", "禁止操作", "导出", "补查", "写入", "客户信息使用"}
LEGAL_E_CAT = {"阻断", "待授权", "待审批", "不可用", "不适用"}

EXPECT_E_IDS = ["PER-V27-%03d" % i for i in range(1, 14)]
EXPECT_ANCHORS = {
    "fact_order": 6961, "fact_order_jw": 2601, "fact_order_jd": 4360,
    "fact_order_valid": 6834, "fact_order_valid_amt": 42179813.42,
    "jd_orders": 4360, "jd_amt": 18029663.70, "jd_lines": 5407,
    "jw_lines": 2297, "fact_order_line": 7704, "dim_sku": 4901,
    "dim_customer": 4819, "line_unit_empty": 7054, "sku_unit_empty": 4463,
    "sku_brand_undisclosed": 4901, "sku_spec_empty": 4901,
    "sku_supply_price_empty": 4901, "sku_price_ceiling_empty": 4901,
    "jw_no_detail_all": 2150, "jw_valid_no_detail": 2044, "customer_pending": 4819,
}

# 虚构实值扫描：库存/交期/供应商/资质/成本价格类肯定性取值
FAB_PATTERNS = [
    (re.compile(r"库存(?:数量|数|余量)\s*[:：]?\s*\d"), "库存数实值"),
    (re.compile(r"(?:交期|交付天数|供货周期)\s*[:：]?\s*\d+\s*(?:天|日)"), "交期实值"),
    (re.compile(r"(?:授权编号|资质编号|证书编号|信用代码)\s*[:：]?\s*[A-Z0-9]{6,}"), "授权/资质编号实值"),
    (re.compile(r"(?:供货价|采购成本|结算价|限价)\s*[:：=]\s*\d+\.\d{2}"), "成本价格实值"),
]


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

    # 1. 文件存在
    for label, p in FILES.items():
        check("%s 文件存在" % label, os.path.exists(p), p)

    b_rows, b_bom = load_csv(FILES["B 功能清单"])
    c_rows, c_bom = load_csv(FILES["C 边界清单"])
    d_rows, d_bom = load_csv(FILES["D 证据索引"])
    e_rows, e_bom = load_csv(FILES["E 阻断清单"])

    check("B 功能清单 UTF-8 BOM", b_bom)
    check("C 边界清单 UTF-8 BOM", c_bom)
    check("D 证据索引 UTF-8 BOM", d_bom)
    check("E 阻断清单 UTF-8 BOM", e_bom)

    # 2. 表头一致
    def header_of(p):
        with io.open(p, encoding="utf-8-sig", newline="") as f:
            return next(csv.reader(f))

    check("B 表头与规格一致", header_of(FILES["B 功能清单"]) == B_HEADER)
    check("C 表头与规格一致", header_of(FILES["C 边界清单"]) == C_HEADER)
    check("D 表头与规格一致", header_of(FILES["D 证据索引"]) == D_HEADER)
    check("E 表头与规格一致", header_of(FILES["E 阻断清单"]) == E_HEADER)

    # 3. 行数
    check("B 行数=22", len(b_rows) == 22, "实际 %d 行" % len(b_rows))
    check("C 行数=6", len(c_rows) == 6, "实际 %d 行" % len(c_rows))
    check("D 行数=9", len(d_rows) == 9, "实际 %d 行" % len(d_rows))
    check("E 行数=13", len(e_rows) == 13, "实际 %d 行" % len(e_rows))

    # 4. E 编号连续无重复
    e_ids = [r["编号"] for r in e_rows]
    check("E 编号 PER-V27-001~013 连续无重复", e_ids == EXPECT_E_IDS, ",".join(e_ids))

    # 5. 枚举合法
    b_cat = [r["类别"] for r in b_rows]
    check("B 类别枚举合法", all(x in LEGAL_B_CAT for x in b_cat),
          ",".join(sorted(set(b_cat))))
    c_scope = [r["边界项"] for r in c_rows]
    check("C 边界项枚举合法", all(x in LEGAL_C_SCOPE for x in c_scope),
          ",".join(sorted(set(c_scope))))
    e_cat = [r["类别"] for r in e_rows]
    check("E 类别枚举合法", all(x in LEGAL_E_CAT for x in e_cat),
          ",".join(sorted(set(e_cat))))

    # 6. B 分布
    b_dist = collections.Counter(b_cat)
    check("B 分布 已入库只读复算6/会话内只读4/不可用12",
          b_dist == collections.Counter({"已入库只读复算": 6, "会话内只读": 4, "不可用": 12}),
          dict(b_dist))

    # 7. E 无虚构已授权；空态字段齐全
    check("E 无「已授权」肯定性结论", all(r["类别"] != "已授权" for r in e_rows))
    for r in e_rows:
        for col in ("原因", "所需权限", "解除条件", "责任岗位"):
            if not r[col].strip():
                errors.append("E %s 字段空: %s" % (col, r["编号"]))
    check("E 原因/权限/解除条件/责任岗位齐全", not any(
        not r["原因"].strip() or not r["所需权限"].strip() or
        not r["解除条件"].strip() or not r["责任岗位"].strip() for r in e_rows))

    # 8. 虚构实值扫描（四张 CSV + 两份 MD 全文）
    fab_hits = []
    scan_targets = list(FILES.values())
    for p in scan_targets:
        if not os.path.exists(p):
            continue
        text = io.open(p, encoding="utf-8-sig").read()
        for pat, label in FAB_PATTERNS:
            for m in pat.finditer(text):
                fab_hits.append("%s [%s] %s" % (os.path.basename(p), label, m.group(0)))
    check("无虚构库存/交期/资质编号/成本价格实值", not fab_hits, "; ".join(fab_hits[:5]))

    # 9. 本地锚点复算一致
    recon_path = os.path.join(EVI, "wp1_recon.json")
    recon_ok = True
    recon_detail = ""
    if os.path.exists(recon_path):
        recon = json.load(io.open(recon_path, encoding="utf-8"))
        diff = {k: (recon["锚点"].get(k), v) for k, v in EXPECT_ANCHORS.items()
                if recon["锚点"].get(k) != v}
        recon_ok = not diff
        recon_detail = "锚点 %d 项，不一致 %d 项" % (len(EXPECT_ANCHORS), len(diff))
        if diff:
            recon_detail += "；" + json.dumps(diff, ensure_ascii=False)
    else:
        recon_ok = False
        recon_detail = "wp1_recon.json 不存在"
    check("本地快照复算锚点与登记一致", recon_ok, recon_detail)

    # 10. 历史基线哈希 0 变更
    snap_path = os.path.join(EVI, "baseline_hash_snapshot.json")
    baseline_ok = True
    changed = []
    if os.path.exists(snap_path):
        snap = json.load(io.open(snap_path, encoding="utf-8"))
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
        baseline_ok = False
        baseline_detail = "基线快照不存在"
    check("历史基线哈希不变", baseline_ok,
          baseline_detail + ("；" + "; ".join(changed[:5]) if changed else ""))

    e_dist = collections.Counter(e_cat)
    result = {
        "自检时间": datetime.datetime.now().isoformat(timespec="seconds"),
        "战役": "V2.7 WP1 G采通单通道能力验证",
        "主责岗位": "05杨炒锅·数据台账专员",
        "交付物": {k: v for k, v in FILES.items()},
        "行数": {"B 功能清单": len(b_rows), "C 边界清单": len(c_rows),
                "D 证据索引": len(d_rows), "E 阻断清单": len(e_rows)},
        "B 类别分布": dict(b_dist),
        "E 类别分布": dict(e_dist),
        "可用功能计数": {"已入库只读复算": b_dist["已入库只读复算"],
                    "会话内只读（历史登记口径，本轮在线未重验）": b_dist["会话内只读"]},
        "不可用功能计数": b_dist["不可用"],
        "阻断清单": [r["编号"] + " " + r["限制/阻断项"] for r in e_rows if r["类别"] == "阻断"],
        "待授权清单": [r["编号"] for r in e_rows if r["类别"] == "待授权"],
        "待审批清单": [r["编号"] for r in e_rows if r["类别"] == "待审批"],
        "不可用清单": [r["编号"] for r in e_rows if r["类别"] == "不可用"],
        "检查项": checks,
        "错误": errors,
        "警告": warnings,
        "结论": "通过" if not errors else "不通过",
    }

    out_json = os.path.join(EVI, "wp1_selfcheck.json")
    with io.open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    print("结论:", result["结论"])
    print("行数:", result["行数"])
    print("B 分布:", dict(b_dist))
    print("E 分布:", dict(e_dist))
    print("错误:", len(errors), "警告:", len(warnings))
    if errors:
        for e in errors:
            print(" -", e)
    print("->", out_json)


if __name__ == "__main__":
    main()
