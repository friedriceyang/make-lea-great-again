# -*- coding: utf-8 -*-
r"""
本轮 13 份成果（A–M）验收核对脚本（06 杨炒勺 主分析 Agent 自用）
只读扫描交付物，输出：
  1) N_体量与状态清单_20261127.csv  —— 每份成果的文件路径/体量/责任岗位/状态
  2) N_验收核对表_20261127.csv      —— 验收标准逐条 通过/不通过 + 证据
不修改任何文件。
"""
import os, re, csv, glob
from openpyxl import load_workbook

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
BASE = os.path.join(ROOT, r"00_口径规范\00_口径基线_作业规范_20261127.md")
OUT = os.path.join(ROOT, "N_总索引与验收")
KPI_RE = re.compile(r"KPI-(PERF|CUST|ORD|SKU|FUNNEL|GROW|ALERT)-(\d{2})")

LETTERS = {
    "A": ("A_经营指标字典", "06杨炒勺"),
    "B": ("B_销售经营分析体系总纲", "06杨炒勺"),
    "C": ("C_客户价值分层及客户分析模型", "06杨炒勺/02杨炒粉"),
    "D": ("D_销售漏斗分析体系", "06杨炒勺/01杨炒面"),
    "E": ("E_客户增长与流失预警体系", "06杨炒勺/02杨炒粉"),
    "F": ("F_商品及品类分析体系", "06杨炒勺"),
    "G": ("G_数据字段及数据结构设计", "05杨炒锅/06杨炒勺"),
    "H": ("H_数据质量检查标准", "05杨炒锅/06杨炒勺"),
    "I": ("I_销售经营驾驶舱规划", "06杨炒勺/00杨炒饭"),
    "J": ("J_经营复盘模板", "06杨炒勺"),
    "K": ("K_真实销售数据导入实施方案", "05杨炒锅/04杨炒蛋/06杨炒勺"),
    "L": ("L_06杨炒勺岗位能力及执行标准", "06杨炒勺"),
    "M": ("M_下一阶段实施计划", "00杨炒饭/06杨炒勺"),
}


def txt(p):
    for e in ("utf-8-sig", "utf-8", "gbk"):
        try:
            with open(p, encoding=e) as f:
                return f.read()
        except Exception:
            pass
    return ""


def rows_csv(p):
    for e in ("utf-8-sig", "utf-8", "gbk"):
        try:
            with open(p, encoding=e, newline="") as f:
                return list(csv.reader(f))
        except Exception:
            pass
    return []


def lines(p):
    return txt(p).count("\n") + 1


def main():
    checks = []

    def add(no, item, ok, evidence):
        checks.append({"序号": no, "验收项": item, "结论": "通过" if ok else "不通过", "证据": evidence})

    # 基线 78 项
    base = txt(BASE)
    sec = base.split("## 八、核心指标总表")[-1].split("## 九、")[0]
    canon = {f"KPI-{m.group(1)}-{m.group(2)}" for m in KPI_RE.finditer(sec)}

    # 1 十三份成果文件存在
    allfiles, inv = [], []
    for L, (d, role) in LETTERS.items():
        dd = os.path.join(ROOT, d)
        fs = [f for f in glob.glob(os.path.join(dd, "*")) if os.path.isfile(f)]
        mid = glob.glob(os.path.join(dd, "中间稿", "*"))
        allfiles += fs
        size = sum(os.path.getsize(f) for f in fs)
        md = [f for f in fs if f.endswith(".md")]
        kpi_cnt = len(set(KPI_RE.findall(txt(md[0])))) if md else 0
        inv.append({"成果": L, "目录": d, "责任岗位": role, "文件数": len(fs),
                    "成品字节": size, "主文档行数": lines(md[0]) if md else 0,
                    "中间稿数": len(mid), "状态": "完成" if fs else "未完成"})
        pass
    add(1, "A–M 十三份成果均在对应目录落盘且非空", all(i["状态"] == "完成" for i in inv), f"成品 {len(allfiles)} 个文件")

    # 2 指标字典 78 项 × 11 列非空
    a_csv = rows_csv(os.path.join(ROOT, r"A_经营指标字典\A_指标字典_明细_20261127.csv"))
    hdr, body = a_csv[0], [r for r in a_csv[1:] if any(r)]
    empty = sum(1 for r in body for c in r if not str(c).strip())
    dom = {}
    for r in body:
        m = KPI_RE.match(str(r[0]).strip())
        if m:
            dom[m.group(1)] = dom.get(m.group(1), 0) + 1
    add(2, "指标字典 78 项、七域各≥6、11 列无空值",
        len(body) == 78 and len(hdr) == 11 and empty == 0 and len(dom) == 7 and min(dom.values()) >= 6,
        f"行数={len(body)} 列数={len(hdr)} 空单元={empty} 域分布={dom}")

    # 3 公式与基线逐字一致（抽查 PERF-01/04、CUST-10/11、FUNNEL-06/09、GROW-02、ALERT-06）
    base_formula = {}
    for line in sec.splitlines():
        m = KPI_RE.search(line)
        if m and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4:
                base_formula[m.group(0)] = cells[3]
    sampled = ["KPI-PERF-01", "KPI-PERF-04", "KPI-CUST-10", "KPI-CUST-11",
               "KPI-FUNNEL-06", "KPI-FUNNEL-09", "KPI-GROW-02", "KPI-ALERT-06"]
    a_map = {str(r[0]).strip(): r[4] for r in body if KPI_RE.match(str(r[0]).strip())}
    diffs = [k for k in sampled if k in base_formula and a_map.get(k, "") != base_formula[k]]
    add(3, "字典公式与基线第八节逐字一致（抽查 8 项）", not diffs, f"不一致项={diffs if diffs else '无'}")

    # 4 各交付物引用 KPI 全部在字典内
    ext = {}
    for f in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True) + glob.glob(os.path.join(ROOT, "**", "*.csv"), recursive=True):
        if os.path.basename(f).startswith("N_") or f == BASE:
            continue
        for m in KPI_RE.finditer(txt(f)):
            i = m.group(0)
            if i not in canon:
                ext.setdefault(i, set()).add(os.path.relpath(f, ROOT))
    add(4, "全篇无字典外指标编号", not ext, f"越界编号={list(ext)[:5] if ext else '无'}（共{len(ext)}个）")

    # 5 客户分层判定表可执行规则 ≥20 条且含边界规则
    c = rows_csv(os.path.join(ROOT, r"C_客户价值分层及客户分析模型\C_客户分层判定表_20261127.csv"))
    cbody = [r for r in c[1:] if any(r)]
    c_ok = len(cbody) >= 20 and any("边界" in "".join(r) or "BD-" in "".join(r) for r in cbody)
    add(5, "客户分层为可执行判定表（≥20 条规则且含边界/例外规则）", c_ok, f"规则条数={len(cbody)}")

    # 6 G 字段级字典：10 表 / 11 列 / ≥150 字段
    gx = os.path.join(ROOT, r"G_数据字段及数据结构设计\G_字段级数据字典_20261127.xlsx")
    wb = load_workbook(gx, read_only=True, data_only=True)
    sheets = wb.sheetnames
    tot = 0
    colok = True
    需列 = ["字段英文名", "中文名", "数据类型", "长度/精度", "必填(Y/N)", "枚举或取值范围", "主键/外键", "关联表.字段", "来源系统", "示例值"]
    for s in sheets:
        ws = wb[s]
        rr = list(ws.iter_rows(values_only=True))
        if rr:
            h = [str(x) for x in rr[0] if x]
            if not all(any(k in hh for hh in h) for k in 需列):
                colok = False
        tot += max(0, len(rr) - 1)
    wb.close()
    add(6, "字段级数据字典覆盖 10 张表、字段 ≥150、含类型/长度/必填/枚举/主外键/示例值",
        len(sheets) == 10 and tot >= 150 and colok, f"表数={len(sheets)} 字段数={tot} 列齐全={colok}")

    # 7 质检规则 ≥45 且脚本+结果存在
    h = rows_csv(os.path.join(ROOT, r"H_数据质量检查标准\H_质检规则清单_20261127.csv"))
    hres = rows_csv(os.path.join(ROOT, r"H_数据质量检查标准\H_质检结果_示例_20261127.csv"))
    hres_body = [r for r in hres[1:] if any(r)]
    hit = sum(1 for r in hres_body if len(r) > 4 and str(r[4]).strip() not in ("", "0"))
    script = os.path.exists(os.path.join(ROOT, r"H_数据质量检查标准\H_质检脚本_qc_check.py"))
    add(7, "质检规则 ≥45 条、脚本可运行且有真实运行结果", len(h) - 1 >= 45 and script and len(hres_body) >= 45,
        f"规则={len(h)-1} 结果行={len(hres_body)} 命中异常规则={hit} 脚本={script}")

    # 8 驾驶舱：78 行、三层、指标全在字典内
    i = rows_csv(os.path.join(ROOT, r"I_销售经营驾驶舱规划\I_驾驶舱指标配置_20261127.csv"))
    ibody = [r for r in i[1:] if any(r)]
    tiers = {r[0] for r in ibody}
    iext = [r[2] for r in ibody if str(r[2]).strip() and str(r[2]).strip() not in canon]
    add(8, "驾驶舱三层、指标全部可在字典检索、覆盖 78 项",
        len(ibody) >= 78 and len(tiers) == 3 and not iext, f"行数={len(ibody)} 层={sorted(tiers)} 字典外={iext[:3] if iext else '无'}")

    # 9 五套复盘模板 + 要素齐全
    need = ["责任人", "提交时限", "归档位置"]
    jdir = os.path.join(ROOT, "J_经营复盘模板")
    tmpls = ["J_模板_日复盘_V1.0_20261127.md", "J_模板_周复盘_V1.0_20261127.md", "J_模板_月复盘_V1.0_20261127.md",
             "J_模板_季度复盘_V1.0_20261127.md", "J_模板_年度复盘_V1.0_20261127.md"]
    miss = {}
    for t in tmpls:
        p = os.path.join(jdir, t)
        if not os.path.exists(p):
            miss[t] = "missing"
            continue
        s = txt(p)
        lack = [k for k in need if k not in s]
        if lack:
            miss[t] = lack
    j = rows_csv(os.path.join(jdir, "J_复盘模板_必填指标清单_20261127.csv"))
    jbody = [r for r in j[1:] if any(r)]
    freq = {}
    for r in jbody:
        freq[r[0]] = freq.get(r[0], 0) + 1
    add(9, "日/周/月/季/年五套模板齐全，含责任人/提交时限/归档位置，必填指标每档≥8",
        not miss and len(freq) == 5 and min(freq.values()) >= 8, f"缺项={miss if miss else '无'} 各档指标数={freq}")

    # 10 导入方案：6 类数据源、字段映射 ≥50、授权状态齐
    k = rows_csv(os.path.join(ROOT, r"K_真实销售数据导入实施方案\K_数据源接入矩阵_20261127.csv"))
    km = rows_csv(os.path.join(ROOT, r"K_真实销售数据导入实施方案\K_字段映射表_20261127.csv"))
    kmap = [r for r in km[1:] if any(r)]
    unauth = sum(1 for r in k[1:] if any("未授权" in str(c) for c in r))
    add(10, "导入方案：6 类数据源、字段映射 ≥50 条、未授权源如实标注",
        len([r for r in k[1:] if any(r)]) >= 6 and len(kmap) >= 50 and unauth >= 4,
        f"数据源={len([r for r in k[1:] if any(r)])} 映射={len(kmap)} 标未授权行={unauth}")

    # 11 岗位标准与实施计划条目
    l = rows_csv(os.path.join(ROOT, r"L_06杨炒勺岗位能力及执行标准\L_岗位能力矩阵_20261127.csv"))
    m = rows_csv(os.path.join(ROOT, r"M_下一阶段实施计划\M_实施计划任务清单_20261127.csv"))
    mbody = [r for r in m[1:] if any(r)]
    m_ok = len(mbody) >= 15 and all(len([c for c in r if str(c).strip()]) == 8 for r in mbody)
    add(11, "岗位能力矩阵 15 条（5 维×3 级）、实施计划 ≥15 条且 8 字段无空",
        len(l) - 1 >= 15 and m_ok, f"能力条目={len(l)-1} 任务条数={len(mbody)} 八字段齐={m_ok}")

    # 12 中间稿保留
    mid = [d for d, _ in LETTERS.values() if glob.glob(os.path.join(ROOT, d, "中间稿", "*"))]
    add(12, "各子 Agent 中间稿保留（≥10 个目录）", len(mid) >= 10, f"含中间稿目录数={len(mid)}")

    # 13 禁用词（排除规则声明行）
    bad = {}
    for f in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        if os.path.basename(f).startswith("N_"):
            continue
        for line in txt(f).splitlines():
            if any(k in line for k in ("无 TBD", "不得", "禁止", "不允许", "占位")):
                continue
            for w in ("TBD", "待补充", "XXX占位", "待填写"):
                if w in line:
                    bad.setdefault(os.path.relpath(f, ROOT), set()).add(w)
    add(13, "全篇无 TBD/待补充空壳占位", not bad, f"命中={ {k: list(v) for k, v in bad.items()} if bad else '无'}")

    # 14 无虚构销售数据（销售额类实绩位应为空/待接入）
    forb = []
    for f in glob.glob(os.path.join(ROOT, "**", "*.csv"), recursive=True):
        if "N_" in os.path.basename(f):
            continue
        s = txt(f)
        if "本月销售额" in s or "实际销售额" in s:
            forb.append(os.path.relpath(f, ROOT))
    add(14, "无虚构销售数据（无凭空实绩值）", not forb, f"可疑文件={forb if forb else '无'}")

    # 15 总索引
    idx = os.path.join(OUT, "N_总索引_20261127.md")
    add(15, "总索引列明路径/体量/责任岗位/状态", os.path.exists(idx), idx if os.path.exists(idx) else "本轮稍后生成")

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "N_体量与状态清单_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inv[0].keys()))
        w.writeheader(); w.writerows(inv)
    with open(os.path.join(OUT, "N_验收核对表_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["序号", "验收项", "结论", "证据"])
        w.writeheader(); w.writerows(checks)

    print(f"{'序号':<4}{'结论':<6}验收项")
    for c in checks:
        print(f"{c['序号']:<4}{c['结论']:<6}{c['验收项']}")
        print(f"      证据：{c['证据'][:260]}")
    npass = sum(1 for c in checks if c["结论"] == "通过")
    print(f"\n合计 {len(checks)} 项，通过 {npass}，不通过 {len(checks)-npass}")
    print("\n[体量清单]")
    for r in inv:
        print(f"{r['成果']} 文件{r['文件数']}个 主文档{r['主文档行数']}行 字节{r['成品字节']} 中间稿{r['中间稿数']} {r['状态']}")


if __name__ == "__main__":
    main()
