# -*- coding: utf-8 -*-
r"""
全篇交叉核验脚本（06 杨炒勺 主分析 Agent 自用，只读交付物，不改任何文件）
检查项：
 1) 基线口径文件中的 KPI 编号清单与总数（78）
 2) 各交付物引用的 KPI 编号是否全部存在于基线（字典外指标=冲突）
 3) 基线中从未被任何交付物引用的 KPI（覆盖缺口）
 4) 每份交付物是否声明「口径来源：00_口径规范\00_口径基线...」
 5) 禁用词（TBD / 待补充 / XXX占位 / 待填）出现情况
 6) 交付物清单与体量（行数/字节）
输出：控制台 + N_总索引与验收\N_交叉核验结果_20261127.csv / .md
"""
import os, re, csv, glob, sys

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
BASE = os.path.join(ROOT, r"00_口径规范\00_口径基线_作业规范_20261127.md")
OUTDIR = os.path.join(ROOT, "N_总索引与验收")
KPI_RE = re.compile(r"KPI-(PERF|CUST|ORD|SKU|FUNNEL|GROW|ALERT)-(\d{2})")
FORBID = ["TBD", "待补充", "XXX占位", "待填写", "此处省略"]


def read_text(p):
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            with open(p, encoding=enc) as f:
                return f.read()
        except Exception:
            continue
    return ""


def main():
    base_txt = read_text(BASE)
    base_ids = {f"KPI-{m.group(1)}-{m.group(2)}" for m in KPI_RE.finditer(base_txt)}
    # 只取「第八节 核心指标总表」段落内的编号
    sec = base_txt.split("## 八、核心指标总表")[-1].split("## 九、")[0] if "## 八、核心指标总表" in base_txt else base_txt
    canon_ids = {f"KPI-{m.group(1)}-{m.group(2)}" for m in KPI_RE.finditer(sec)}
    print(f"[基线] 全文出现的 KPI 编号 {len(base_ids)} 个；第八节总表内 {len(canon_ids)} 个")

    files = []
    for ext in ("*.md", "*.csv"):
        files += glob.glob(os.path.join(ROOT, "**", ext), recursive=True)
    files = [f for f in files if os.path.abspath(f) != os.path.abspath(BASE)]
    files = [f for f in files if not f.lower().endswith("verify_consistency.py")]

    rows = []
    unknown = {}
    cover = {}
    for p in sorted(files):
        txt = read_text(p)
        ids = {f"KPI-{m.group(1)}-{m.group(2)}" for m in KPI_RE.finditer(txt)}
        for i in ids:
            cover[i] = cover.get(i, 0) + 1
        bad = sorted(i for i in ids if i not in canon_ids)
        for b in bad:
            unknown.setdefault(b, []).append(os.path.relpath(p, ROOT))
        # 禁用词：逐行判定，排除「无 TBD/不得/禁止/占位」这类规则声明行
        forbid = []
        for line in txt.splitlines():
            if any(k in line for k in ("无 TBD", "不得", "禁止", "不允许", "占位")):
                continue
            for w in FORBID:
                if w in line and w not in forbid:
                    forbid.append(w)
        # 口径来源声明：仅对 md 正文强制（CSV 数据表无表头前言）
        declares = (("00_口径基线" in txt) or ("口径基线_作业规范" in txt)) if p.lower().endswith(".md") else True
        n = txt.count("\n") + 1
        rows.append({
            "文件": os.path.relpath(p, ROOT),
            "字节": os.path.getsize(p),
            "行数": n,
            "引用KPI数": len(ids),
            "字典外KPI": ";".join(bad) if bad else "",
            "声明口径来源": "是" if declares else "否",
            "禁用词": ";".join(forbid) if forbid else "",
        })

    missing = sorted(canon_ids - set(cover))
    print(f"[文件] 扫描 {len(rows)} 份")
    print(f"[冲突] 字典外 KPI 编号 {len(unknown)} 个：{unknown if unknown else '无'}")
    print(f"[缺口] 从未被引用的 KPI {len(missing)} 个：{missing if missing else '无'}")
    nd = [r["文件"] for r in rows if r["声明口径来源"] == "否"]
    print(f"[声明] 未声明口径来源 {len(nd)} 份：{nd if nd else '无'}")
    fw = [(r["文件"], r["禁用词"]) for r in rows if r["禁用词"]]
    print(f"[禁用词] {len(fw)} 份：{fw if fw else '无'}")

    os.makedirs(OUTDIR, exist_ok=True)
    outp = os.path.join(OUTDIR, "N_交叉核验结果_20261127.csv")
    with open(outp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["文件"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["文件"]))

    md = [f"# 交叉核验结果（脚本，基准日 2026-11-27）\n",
          f"- 基线第八节指标总数：{len(canon_ids)}",
          f"- 扫描交付物：{len(rows)} 份",
          f"- 字典外指标：{len(unknown)} 个",
          f"- 未被引用指标：{len(missing)} 个",
          f"- 未声明口径来源：{len(nd)} 份",
          f"- 出现禁用词：{len(fw)} 份\n",
          "## 字典外指标（必须返工）\n"]
    md += [f"- {k} → {', '.join(v)}" for k, v in sorted(unknown.items())] or ["- 无"]
    md.append("\n## 未被引用的指标\n")
    md += [f"- {m}" for m in missing] or ["- 无"]
    md.append("\n## 各文件体量\n\n| 文件 | 行数 | 字节 | 引用KPI数 | 声明口径来源 | 禁用词 |\n|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda x: x["文件"]):
        md.append(f"| {r['文件']} | {r['行数']} | {r['字节']} | {r['引用KPI数']} | {r['声明口径来源']} | {r['禁用词'] or '—'} |")
    with open(os.path.join(OUTDIR, "N_交叉核验结果_20261127.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"[输出] {outp}")


if __name__ == "__main__":
    main()
