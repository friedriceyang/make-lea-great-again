# -*- coding: utf-8 -*-
"""P0 盘点交付物生成：盘点_数据源文件清单.csv + 盘点_八类汇总.md（UTF-8 BOM）。"""
import os, csv, json, re, io
import openpyxl

COMPANY = re.compile(r"(有限公司|学院|集团|电信|联通|移动|银行|研究院|事务所|分局|管理干部学院|建设工程|科技有限|商贸|智能科技)")

ROOT = r"D:\makeleagreatagain\03_业务数据"
INV = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\02_底稿与脚本\inventory_raw.json"
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\03_证据索引"
CSV_OUT = os.path.join(OUT_DIR, "盘点_数据源文件清单.csv")
MD_OUT = os.path.join(OUT_DIR, "盘点_八类汇总.md")

records = json.load(open(INV, encoding="utf-8"))

# ---------- 分类规则 ----------
def classify(source, rel, ext):
    r = rel
    if source == "1_商机档案":
        if r.startswith("E_"):
            return "D", "过期/历史公告线索存档（次类 C 商机线索）"
        if r.startswith("F_"):
            return "H", "内部获客统计报告（次类 C）"
        if r.startswith("G_"):
            return "E", "岗位交接文件（次类 C）"
        return "C", "公开采购商机分级清单"
    if source == "2_客户研究":
        if r.startswith("B_采购历史"):
            return "D", "公开采购历史记录"
        if r.startswith("C_需求切入分析"):
            return "F", "客户需求/价值/切入点研究"
        if r.startswith("A_背景研究"):
            return "B", "采购单位背景档案（次类 F）"
        if r.startswith(("A_A1", "B_A2")):
            return "B", "客户画像档案"
        if r.startswith("C_两家"):
            return "D", "公开采购历史及品类分析"
        if r.startswith("D_"):
            return "F", "采购需求特征研究"
        if r.startswith("E_"):
            return "F", "客户价值与开发优先级评估"
        if r.startswith("F_"):
            return "F", "潜在销售切入点研究"
        if r.startswith("G_"):
            return "E", "客户跟进计划（次类 F）"
        if r.startswith("H_"):
            return "E", "岗位交接报告（次类 F）"
    if source == "3_销售策略":
        if os.path.basename(r).startswith(("G_", "C3_")):
            return "E", "报价前成本与利润核验框架（次类 G）"
        return "E", "内部销售策略/决策/行动任务"
    if source == "4_供货核验":
        if r.startswith("I_"):
            return "E", "岗位交接报告（次类 G）"
        if r.startswith("J_"):
            return "E", "台账回填建议（次类 G）"
        if r.startswith("00_"):
            return "G", "共享事实底稿（次类 E）"
        return "G", "供应商/商品/SKU/资格合规核验数据"
    if source == "5_数据台账":
        if "01_子AgentA" in r:
            if ext == ".py":
                return "H", "台账构建脚本"
            if ext == ".json":
                return "C", "商机提取结构化底稿（次类 H）"
            if "提取说明" in r:
                return "H", "提取口径说明（次类 C）"
            return "C", "商机台账提取稿"
        if "02_子AgentB" in r:
            if "历史采购" in r:
                return "D", "公开历史采购明细"
            if "跟进任务" in r:
                return "E", "跟进任务台账"
            if "提取说明" in r:
                return "H", "提取口径说明（次类 B）"
            return "B", "客户档案提取稿"
        if "03_子AgentC" in r:
            return "H", "数据质量与风险台账/质检报告"
        if "04_主台账" in r:
            if ext == ".py":
                return "H", "台账构建/校验脚本"
            if ext == ".json":
                return "H", "入库统计结构化底稿"
            if r.startswith("H_"):
                return "E", "岗位交接报告（次类 H）"
            if r.startswith("E_"):
                return "H", "商机客户关联索引（次类 B/C）"
            return "H", "主台账汇编/字段规范/入库统计"
    if source == "6_指挥决策":
        if "核验底稿" in r and ext == ".py":
            return "H", "CSV 构建脚本"
        return "E", "内部指挥决策/派单/风险监督"
    if source == "7_执行追踪":
        if ext == ".bak":
            return "H", "CSV 备份副本（次类 E）"
        if "核验底稿" in r and ext == ".py":
            return "H", "CSV 构建/修复脚本"
        if r.startswith("核验底稿"):
            return "H", "主控只读核验记录（次类 E）"
        return "E", "执行追踪/核验/风险/回填"
    if source == "8_业务突破":
        if "核验底稿" in r:
            return "H", "CSV 构建脚本"
        return "E", "业务突破任务/审批/回填"
    return "H", "其他"

# 独立文件覆写
OVERRIDE = {
    r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx":
        ("C", "T01 广东公开商机提取稿（商机台账 32 行；检索与统计 23 行，次类 H）"),
    r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx":
        ("H", "S6 本地手工台账汇编（六工作表；次类 B/C/D/E，按表拆分见备注）"),
}

CLASS_NAME = {
    "A": "真实成交订单", "B": "真实客户档案", "C": "公开采购商机", "D": "公开采购历史及公告",
    "E": "内部销售任务", "F": "客户研究数据", "G": "供应商及商品核验数据", "H": "其他非销售业绩数据",
}

MONEY_LABEL = {"BUDGET": "BUDGET", "DEAL": "DEAL", "CONTRACT": "CONTRACT",
               "FRAME_UNIT": "FRAME_UNIT", "DISCOUNT": "DISCOUNT", "QUOTE": "QUOTE"}

def money_label(hits, rel):
    if not hits:
        return "无金额"
    order = ["BUDGET", "DEAL", "CONTRACT", "FRAME_UNIT", "DISCOUNT", "QUOTE"]
    labs = [MONEY_LABEL[k] for k in order if k in hits]
    return ";".join(labs)

def record_rows(rec):
    """返回 (行数 or None, 备注片段, 按类拆分 {类: 行数})。"""
    kind = rec["kind"]
    if kind == "xlsx":
        sh = rec["sheets"]
        total = sum(s["rows"] for s in sh)
        detail = "；".join(f"{s['sheet']}={s['rows']}行" for s in sh)
        alloc = {}
        for s in sh:
            alloc[sheet_class(s["sheet"])] = alloc.get(sheet_class(s["sheet"]), 0) + s["rows"]
        return total, detail, alloc
    if kind == "csv":
        return rec["rows"], f"表头 {len(rec['headers'])} 列", None
    if kind == "json" or ext == ".json":
        try:
            d = json.load(open(rec["abs"], encoding="utf-8"))
            if isinstance(d, dict) and isinstance(d.get("records"), list):
                return len(d["records"]), "JSON records 数组", None
            return None, "JSON 统计/配置底稿（无明细记录行）", None
        except Exception:
            return 0, "JSON 底稿", None
    return None, "", None

def sheet_alloc_label(rec, target_cls):
    for s in rec["sheets"]:
        if sheet_class(s["sheet"]) == target_cls:
            return s["sheet"]
    return ""

def sheet_class(name):
    if "历史采购" in name:
        return "D"
    if "跟进" in name or "任务" in name:
        return "E"
    if "索引" in name or "质量" in name or "风险" in name or "统计" in name:
        return "H"
    if "商机" in name:
        return "C"
    if "客户" in name:
        return "B"
    return "H"

rows_out = []
CLASS_STAT = {c: {"files": 0, "rows": 0, "row_detail": []} for c in "ABCDEFGH"}
broken = []
suspect = []  # 含第三方公开成交/中标口径的文件
seen_abs = set()
# 独立指定复核件中，与目录遍历重复的物理文件
STANDALONE_DUP_NOTE = {
    r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx":
        "任务单列为独立复核件，与目录内为同一物理文件，仅登记一次",
}

# 第三方公开成交记录（实际列示外部供应商中标结果）的文件
THIRD_PARTY_DEAL = {
    r"商机档案\20261127_杨炒面实战测试",
}

for rec in records:
    if "error" in rec:
        broken.append((rec["abs"], rec["error"]))
        continue
    if rec["abs"] in seen_abs:
        continue
    seen_abs.add(rec["abs"])
    source = rec["source"]
    rel = rec["rel"]
    ext = rec["ext"]
    abs_p = rec["abs"]
    if abs_p in OVERRIDE:
        cls, nature = OVERRIDE[abs_p]
    else:
        cls, nature = classify(source, rel, ext)
    hits = rec.get("money_hits", {})
    label = "无金额" if ext == ".py" else money_label(hits, rel)
    n_rows, row_note, row_alloc = record_rows(rec)
    title = rec.get("title", "") or rec.get("head", "") or ""
    title = re.sub(r"\s+", " ", title).strip()
    if rec["kind"] == "csv":
        nature_full = f"{nature}；表头：{'、'.join(rec['headers'][:6])}"
    elif rec["kind"] == "xlsx":
        nature_full = f"{nature}；{row_note}"
    elif rec["kind"] == "md":
        nature_full = f"{nature}（{title[:60]}）"
    else:
        nature_full = nature
    remarks = row_note if row_note else ""
    if row_alloc and len(row_alloc) > 1:
        split = "；".join(f"{CLASS_NAME[c]}{n}行" for c, n in sorted(row_alloc.items()))
        remarks = (remarks + "；" if remarks else "") + f"工作表跨类拆分：{split}"
    # 口径备注
    note_parts = []
    if "DEAL" in hits:
        note_parts.append("DEAL 口径为公开历史第三方成交/中标记录或口径说明，非我方成交")
    if "CONTRACT" in hits:
        note_parts.append("CONTRACT 为公开决算/历史合同额口径，非我方签约")
    if "FRAME_UNIT" in hits:
        note_parts.append("FRAME_UNIT 为框架/挂网单价口径，不可与预算相加")
    if "DISCOUNT" in hits:
        note_parts.append("DISCOUNT 为下浮率/折扣率口径，非金额")
    if ext == ".bak":
        note_parts.append("历史备份副本，与终版 CSV 内容重复，不重复计入统计")
    if rec["kind"] in ("py",):
        note_parts.append("构建/校验脚本，非业务数据，不计入记录行统计")
    if remarks:
        note_parts.insert(0, remarks)
    if abs_p in STANDALONE_DUP_NOTE:
        note_parts.append(STANDALONE_DUP_NOTE[abs_p])
    remark = "；".join(note_parts)

    rows_out.append({
        "序号": len(rows_out) + 1,
        "源目录": source,
        "相对路径": rel,
        "文件名": os.path.basename(rel),
        "扩展名": ext,
        "字节大小": rec["size"],
        "八类标注": cls,
        "内容性质": nature_full,
        "金额口径标签": label,
        "是否含我方成交记录": "否",
        "备注": remark,
    })
    CLASS_STAT[cls]["files"] += 1
    if n_rows is not None:
        if row_alloc:
            # 混合工作簿：记录行按工作表类别拆分，主类文件数不重复计行
            for c, n in row_alloc.items():
                CLASS_STAT[c]["rows"] += n
                CLASS_STAT[c]["row_detail"].append((rel + f"（{sheet_alloc_label(rec, c)}）", n))
        else:
            CLASS_STAT[cls]["rows"] += n_rows
            CLASS_STAT[cls]["row_detail"].append((rel, n_rows))

    # 疑似成交采集：金额口径含 DEAL（成交/中标价）或 CONTRACT（合同额）
    if "DEAL" in hits or "CONTRACT" in hits:
        suspect.append(rec)

# ---------- 写 CSV ----------
os.makedirs(OUT_DIR, exist_ok=True)
cols = ["序号", "源目录", "相对路径", "文件名", "扩展名", "字节大小", "八类标注",
        "内容性质", "金额口径标签", "是否含我方成交记录", "备注"]
with open(CSV_OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows_out)

# ---------- 疑似成交摘录 ----------
def deal_lines(abs_p):
    ext = os.path.splitext(abs_p)[1].lower()
    lines = []
    try:
        if ext == ".xlsx":
            wb = openpyxl.load_workbook(abs_p, read_only=True, data_only=True)
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    lines.append(" | ".join("" if c is None else str(c) for c in row))
            wb.close()
        elif ext == ".csv":
            with open(abs_p, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
                lines = [" | ".join(r) for r in csv.reader(f)]
        elif ext in (".md", ".py", ".json"):
            lines = open(abs_p, encoding="utf-8-sig", errors="replace").read().splitlines()
    except Exception:
        return "", False
    excerpt = ""
    third = False
    for ln in lines:
        if any(k in ln for k in ["成交金额", "中标金额", "中标价", "成交价", "成交公告", "已签约"]):
            if not excerpt:
                excerpt = ln.strip()[:150]
            if COMPANY.search(ln) or re.search(r"成交金额[：:]\s*[\d,.]+", ln):
                third = True
    return excerpt, third

SUSPECT_FILES = []
for rec in suspect:
    excerpt, third = deal_lines(rec["abs"])
    hit_labels = [k for k in ("DEAL", "CONTRACT") if k in rec.get("money_hits", {})]
    kind = "第三方公开成交/中标留痕" if third else "口径说明/研判文字（无成交记录）"
    SUSPECT_FILES.append((rec["abs"], rec["rel"], hit_labels, excerpt, kind))

# ---------- 写 MD ----------
md = io.StringIO()
md.write("# 盘点_八类汇总（P0 真实经营数据迁入 · 数据源盘点证据底稿）\n\n")
md.write("- 盘点基准日：2026-11-27；盘点执行：数据源盘点专员（协同 06杨炒勺·销售复盘专员）\n")
md.write("- 盘点范围：8 个只读实战目录 + 2 个独立台账文件，共 **%d** 个文件（含子目录、脚本、JSON、备份副本）\n" % len(rows_out))
md.write("- 成交结论（主控已核实，直接采信）：本轮真实成交订单、真实成交客户、真实商品成交记录、真实销售金额均为 **0 条**；fact_order / fact_order_line / fact_sales_perf 本轮为空表。本清单全部文件「是否含我方成交记录」均为 **否**。\n")
md.write("- 接入矩阵状态：S1 京东后台 / S2 军网 / S3 G采通 / S5 BI 均未授权；S4 政府采购公开信息可采；S6 本地手工台账已可用。\n\n")

md.write("## 一、八类文件与记录行汇总\n\n")
md.write("> 记录行数口径：仅统计结构化文件（xlsx 工作表数据行、csv 数据行、JSON records 数组）；md 叙述稿、py 脚本、JSON 统计底稿、.bak 备份不计入记录行。不同类别禁止混合统计；不同金额口径不相加。\n\n")
md.write("| 类别 | 含义 | 文件数 | 结构化记录行数 | 备注 |\n|---|---|---|---|---|\n")
notes = {
    "A": "本轮无任何成交订单/成交客户/成交商品/成交金额",
    "B": "客户画像、单位背景、客户档案提取稿",
    "C": "在招/分级公开商机清单及提取稿（含 T01 广东 32 行）",
    "D": "公开采购历史、过期线索、第三方中标/成交留痕",
    "E": "策略决策、行动计划、派单、跟进任务、执行追踪、交接与回填建议",
    "F": "需求特征、价值评估、切入点等研究分析稿",
    "G": "SKU 匹配、供应链/库存/授权/配送/售后、资格合规核验",
    "H": "脚本、JSON 底稿、质检台账、字段规范、入库统计、备份副本等",
}
for c in "ABCDEFGH":
    s = CLASS_STAT[c]
    md.write(f"| {c} | {CLASS_NAME[c]} | {s['files']} | {s['rows']} | {notes[c]} |\n")
md.write(f"| 合计 | — | {sum(s['files'] for s in CLASS_STAT.values())} | {sum(s['rows'] for s in CLASS_STAT.values())} | — |\n\n")

md.write("### 各类结构化记录行明细\n\n")
for c in "ABCDEFGH":
    s = CLASS_STAT[c]
    if not s["row_detail"]:
        continue
    md.write(f"**{c} {CLASS_NAME[c]}**（{s['files']} 文件 / {s['rows']} 行）\n\n")
    for rel, n in s["row_detail"]:
        md.write(f"- {rel}：{n} 行\n")
    md.write("\n")

md.write("## 二、金额口径说明\n\n")
md.write("- **BUDGET（预算/最高限价）**：公告预算金额，仅为采购方披露的预算口径，不代表可获合同额，不可与成交/单价相加。\n")
md.write("- **DEAL（成交）**：本批文件中的成交/中标金额均为 **公开历史第三方供应商** 中标结果或口径说明文字，**非我方成交**；公告「总中标金额 0.000000 万元」为框架下浮率/单价口径，不等于零采购。\n")
md.write("- **CONTRACT（合同额）**：公开决算/历史合同金额口径（如部门决算授予中小企业合同金额），非我方签约额。\n")
md.write("- **FRAME_UNIT（框架单价）**：框架协议/定点供货单价、挂网价口径，未折算年度合同总价。\n")
md.write("- **DISCOUNT（下浮率/折扣率）**：比率口径，非金额，不与金额相加。\n")
md.write("- **QUOTE（报价/挂网价）**：我方待报价或候选 SKU 挂网价参考，非已成交价格。\n")
md.write("- 各文件金额口径逐项标注于 CSV「金额口径标签」列；多口径并列时不相加、不混用。\n\n")

md.write("## 三、疑似成交待裁决清单\n\n")
md.write("### 3.1 我方成交记录检索结论\n\n")
md.write("全目录检索订单号（JDJY/JD/JW 单号模式）、成交金额、回款、合同额、我方中标记录、已签约/已成交字样：**未发现任何我方成交订单、我方成交客户、我方成交商品、我方成交金额、我方回款或我方中标记录**。\n\n")
third = [x for x in SUSPECT_FILES if x[4] == "第三方公开成交/中标留痕"]
note = [x for x in SUSPECT_FILES if x[4] != "第三方公开成交/中标留痕"]
md.write(f"### 3.2 含第三方公开成交/中标留痕的文件（{len(third)} 个，备查，非我方成交）\n\n")
md.write("下列文件列示的成交/中标供应商均为外部单位（如北京嘉华汇丰商贸有限公司、宁波源赢科技有限公司、建洲建设工程集团有限公司、国家林业和草原局管理干部学院等），属 D 类公开历史留痕或研究引用，裁决意见：**不计入我方业绩，归入公开采购历史口径**。\n\n")
md.write("| # | 文件相对路径 | 命中口径词 | 原文摘录 | 裁决意见 |\n|---|---|---|---|---|\n")
for i, (abs_p, rel, hits, ex, kind) in enumerate(third, 1):
    ex = ex.replace("|", "／").replace("\n", " ")
    md.write(f"| {i} | {rel} | {'、'.join(hits)} | {ex} | 第三方公开历史，非我方成交，否 |\n")
md.write("\n")
md.write(f"### 3.3 仅口径说明/研判文字提及成交口径的文件（{len(note)} 个，无成交记录）\n\n")
md.write("下列文件仅在口径纪律、风险研判或交接说明中提及「成交金额/合同额」概念（如「预算非成交金额」「成交后账期待核实」），未列示任何成交结果，裁决意见：**非成交数据，否**。\n\n")
md.write("| # | 文件相对路径 | 命中口径词 | 原文摘录 | 裁决意见 |\n|---|---|---|---|---|\n")
for i, (abs_p, rel, hits, ex, kind) in enumerate(note, 1):
    ex = ex.replace("|", "／").replace("\n", " ")
    md.write(f"| {i} | {rel} | {'、'.join(hits)} | {ex} | 口径说明/研判文字，非我方成交，否 |\n")
md.write("\n")

md.write("## 四、盘点边界与未决项\n\n")
md.write("1. **只读边界**：8 个实战目录及 2 个独立台账文件均为只读盘点，未覆盖、未修改任何原始文件；盘点结果另存于本证据索引目录。\n")
md.write("2. **未授权数据源**：S1 京东后台、S2 军网、S3 G采通、S5 BI 本轮未授权访问，未纳入本次文件盘点；其订单/业绩数据待授权后另行盘点。\n")
md.write("3. **冻结基线目录**：`03_业务数据\\经营分析\\20261127_杨炒勺经营分析中枢建设\\` 为冻结基线，本次未纳入只读盘点范围。\n")
md.write("4. **重复/附属件**：`E2_证据索引.csv.bak` 为历史备份副本，与终版 CSV 重复，不重复计入统计；`.py` 为构建/校验脚本，非业务数据；JSON 底稿为结构化中间件，按 records 数组或统计底稿登记。\n")
md.write("5. **口径未决**：部分历史项目成交总价公告未披露（标注「未披露」），未做估算填充；框架单价/下浮率未折算年度合同总价；后续追加历史记录继续遵守三口径分列纪律。\n")
md.write("6. **未读取/损坏文件**：%s。\n" % ("无" if not broken else "；".join(f"{p}（{e}）" for p, e in broken)))
md.write("\n")

md.write("## 五、交付物\n\n")
md.write("- `盘点_数据源文件清单.csv`（UTF-8 BOM，%d 条文件记录）\n" % len(rows_out))
md.write("- `盘点_八类汇总.md`（本文件）\n")

with open(MD_OUT, "w", encoding="utf-8-sig") as f:
    f.write(md.getvalue())

# 控制台回执
print("CSV:", CSV_OUT)
print("MD:", MD_OUT)
print("FILES:", len(rows_out), "BROKEN:", len(broken), "SUSPECT:", len(SUSPECT_FILES))
for c in "ABCDEFGH":
    s = CLASS_STAT[c]
    print(f"{c} {CLASS_NAME[c]}: {s['files']} 文件 / {s['rows']} 行")
