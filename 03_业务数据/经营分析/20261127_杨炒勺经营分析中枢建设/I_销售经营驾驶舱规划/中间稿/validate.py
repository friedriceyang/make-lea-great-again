# -*- coding: utf-8 -*-
"""交付物合规校验：KPI 字典内、禁词、CSV BOM、十段式段落、指标条数。"""
import csv, os, re, sys, glob

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
I_DIR = os.path.join(BASE, "I_销售经营驾驶舱规划")
J_DIR = os.path.join(BASE, "J_经营复盘模板")
sys.path.insert(0, os.path.join(I_DIR, "中间稿"))
from kpi_master import KPI_MASTER

KPI_RE = re.compile(r"KPI-[A-Z]+-\d{2}")
FORBIDDEN = ["TBD", "待补充", "XXX占位", "xxx占位"]
TEN_SECTIONS = [
    "一、经营总览", "二、核心问题", "三、客户分析", "四、商品分析", "五、商机分析",
    "六、风险预警", "七、增长机会", "八、行动任务建议", "九、给00杨炒饭的经营建议", "十、数据质量报告",
]

def files_of(d):
    out = []
    for p in glob.glob(os.path.join(d, "**", "*.*"), recursive=True):
        if os.path.isfile(p) and os.path.splitext(p)[1].lower() in (".md", ".csv"):
            out.append(p)
    return out

def main():
    errors, warnings = [], []
    all_kpis = {}

    for path in files_of(I_DIR) + files_of(J_DIR):
        rel = os.path.relpath(path, BASE)
        is_mid = "中间稿" in path
        raw = open(path, "rb").read()
        if path.lower().endswith(".csv"):
            if not raw.startswith(b"\xef\xbb\xbf"):
                errors.append(f"[CSV 无 BOM] {rel}")
        text = raw.decode("utf-8-sig")

        # 禁词
        for w in FORBIDDEN:
            if w in text:
                errors.append(f"[禁词「{w}」] {rel}")

        # KPI 编号合法性
        for m in KPI_RE.findall(text):
            all_kpis.setdefault(m, []).append(rel)
            if m not in KPI_MASTER:
                errors.append(f"[字典外指标 {m}] {rel}")

        # CSV 行级校验：编号与中文名一致
        if path.lower().endswith(".csv"):
            rows = list(csv.reader(text.splitlines()))
            header = rows[0]
            for i, row in enumerate(rows[1:], start=2):
                if len(row) != len(header):
                    errors.append(f"[CSV 列数不符] {rel} 第 {i} 行：{len(row)} 列")
                # 找 KPI 列
                for cell in row:
                    if KPI_RE.fullmatch(cell.strip()):
                        kpi = cell.strip()
                        if kpi not in KPI_MASTER:
                            errors.append(f"[CSV 字典外 {kpi}] {rel} 第 {i} 行")
                # J 清单：中文名列核对
                if "KPI编号" in header:
                    ki = header.index("KPI编号"); ni = header.index("中文名")
                    kpi = row[ki].strip()
                    if kpi in KPI_MASTER and row[ni].strip() != KPI_MASTER[kpi]:
                        errors.append(f"[CSV 中文名不符] {rel} 第 {i} 行：{kpi}={row[ni]}")

        # 十段式段落校验（月/季/年模板）
        if re.search(r"J_模板_(月|季度|年度)复盘", os.path.basename(path)):
            for sec in TEN_SECTIONS:
                if sec not in text:
                    errors.append(f"[缺十段式段落「{sec}」] {rel}")

    # 各档指标条数（J 清单 CSV）
    j_csv = os.path.join(J_DIR, "J_复盘模板_必填指标清单_20261127.csv")
    if os.path.exists(j_csv):
        rows = list(csv.reader(open(j_csv, encoding="utf-8-sig")))
        header, data = rows[0], rows[1:]
        from collections import Counter
        c = Counter(r[0] for r in data)
        for freq in ["日", "周", "月", "季", "年"]:
            if c[freq] < 8:
                errors.append(f"[J 清单 {freq} 档指标 {c[freq]} 个 <8]")
        print("J 清单各档指标数：", dict(c))

    # I CSV 分层统计
    i_csv = os.path.join(I_DIR, "I_驾驶舱指标配置_20261127.csv")
    if os.path.exists(i_csv):
        rows = list(csv.reader(open(i_csv, encoding="utf-8-sig")))
        from collections import Counter
        c = Counter(r[0] for r in rows[1:])
        print("I 配置各层指标数：", dict(c))
        # 状态枚举校验
        si = rows[0].index("当前状态")
        for r in rows[1:]:
            if r[si] not in ("可计算", "数据未接入"):
                errors.append(f"[状态枚举非法] {r[2]}：{r[si]}")

    used = sorted(all_kpis)
    print(f"\n交付物引用 KPI 种类：{len(used)} / 78")
    unused = sorted(set(KPI_MASTER) - set(used))
    print(f"未被引用 KPI（{len(unused)}）：")
    for u in unused:
        print("  -", u, KPI_MASTER[u])

    print("\n=== 错误 ===")
    if errors:
        for e in errors: print(" ", e)
    else:
        print("  无")
    print("\n=== 警告 ===")
    for w in warnings: print(" ", w)
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
