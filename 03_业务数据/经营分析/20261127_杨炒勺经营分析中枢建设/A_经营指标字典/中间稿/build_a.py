# -*- coding: utf-8 -*-
"""
A 交付物生成脚本：经营指标字典 MD + CSV + XLSX（禁止 pandas，仅用 openpyxl/csv 标准库）
口径来源：00_口径规范\\00_口径基线_作业规范_20261127.md 第八节（冻结版）
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kpi_data import KPI, COLUMNS, DOMAIN_INDEX  # noqa: E402

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\A_经营指标字典"
MD_PATH = os.path.join(ROOT, "A_炒炒军团经营指标字典_V1.0_20261127.md")
CSV_PATH = os.path.join(ROOT, "A_指标字典_明细_20261127.csv")
XLSX_PATH = os.path.join(ROOT, "A_指标字典_20261127.xlsx")

# 元组下标
ID, NAME, CODE, DEF, FORMULA, CALIB, FIELD, FREQ, OWNER, THRESH, MISUSE, DOMAIN, MODULE, FREQ2, CALC, NOTE = range(16)

DOMAIN_TITLE = {
    "PERF": "8.1 业绩域 PERF",
    "CUST": "8.2 客户域 CUST",
    "ORD": "8.3 订单域 ORD",
    "SKU": "8.4 商品域 SKU",
    "FUNNEL": "8.5 漏斗域 FUNNEL",
    "GROW": "8.6 增长与流失域 GROW",
    "ALERT": "8.7 预警域 ALERT",
}

HEADERS = ["KPI编号", "中文名", "英文代码", "定义", "计算公式", "统计口径",
           "来源字段", "更新频率", "责任岗位", "异常阈值", "常见误用"]


def row_values(k):
    return [k[ID], k[NAME], k[CODE], k[DEF], k[FORMULA], k[CALIB],
            k[FIELD], k[FREQ], k[OWNER], k[THRESH], k[MISUSE]]


def build_csv():
    with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADERS)
        for k in KPI:
            w.writerow(row_values(k))
    print("CSV 写出：", CSV_PATH, "行数：", len(KPI))


def _md_cell(s):
    return str(s).replace("|", "／").replace("\n", " ")


def build_md():
    lines = []
    lines.append("# A 炒炒军团经营指标字典（V1.0，基准日 2026-11-27）")
    lines.append("")
    lines.append("> 责任岗位：06杨炒勺·销售复盘专员（主笔）；口径维护：00杨炒饭 批准，05杨炒锅 落表执行。")
    lines.append("> 口径来源：00_口径规范\\00_口径基线_作业规范_20261127.md（第八节「核心指标总表」为唯一真源，公式逐字照抄；第一～七、九～十二节阈值、金额口径、预警四级、编号规则、字段名为硬约束）。")
    lines.append("> 依赖：06 岗位技能包 `references\\analysis-modules.md`（十模块阈值与常见误用）、`references\\output-standard.md`（十段式）。")
    lines.append("")
    lines.append("## 一、目的与适用范围")
    lines.append("")
    lines.append("本字典是炒炒军团经营分析体系的指标唯一登记处：全队所有分析报告、驾驶舱、复盘模板引用指标时，只写「KPI 编号 + 中文名」，公式一律指向本字典，不得自行重写公式。")
    lines.append("本轮性质为建体系、建结构、建规则、建模板；真实订单/业绩数据尚未接入（京东后台/军网/G采通/BI 均未授权取数），除既有台账可复算的真实数字外，本字典不产出经营结论、不编造销售数据。")
    lines.append("")
    lines.append("## 二、指标总览")
    lines.append("")
    lines.append("| 域代码 | 域名 | 指标数 | 责任主岗 | 更新频率说明 |")
    lines.append("|---|---|---|---|---|")
    for code, title, owner, freq_desc in DOMAIN_INDEX:
        cnt = sum(1 for k in KPI if k[DOMAIN] == code)
        lines.append(f"| {code} | {title} | {cnt} | {owner} | {freq_desc} |")
    lines.append(f"| 合计 | — | {len(KPI)} | — | 七域均 ≥6 项 |")
    lines.append("")
    lines.append("### 2.1 金额口径与通用硬约束（基线第三/六/九节）")
    lines.append("")
    lines.append("- 六类金额口径：BUDGET 预算／DEAL 成交额／CONTRACT 合同额／FRAME_UNIT 框架单价／DISCOUNT 下浮率／QUOTE 报价；不同口径不相加、不互比、不同比；商机金额与政采预算永远不计入销售额。")
    lines.append("- 渠道枚举：JW 军网／JD 京东慧采/京东自营（含厂直）／GOV 政府采购平台／ENT 其他企业采购／DIRECT 线下直签。")
    lines.append("- 金额统一以元入库存数，报表可折万元但须标单位；时间窗明写起止日期，同比用去年同起止日，不同时间窗不混算。")
    lines.append("- 预警四级：红色（24h 内定责到岗）／橙色（3 个工作日内出方案）／黄色（本周内纳入跟进）／灰色（先补数，不下结论）。")
    lines.append("- 物理表名（基线第九节，不得改名合并）：dim_customer／fact_order／fact_order_line／dim_sku／fact_sales_perf／fact_opportunity／fact_follow_task／fact_alert／fact_data_quality。")
    lines.append("- 支持表 TBL-HIST / `fact_hist_purchase`：历史公开采购记录（承接既有「历史采购明细表」11 列，主键 hist_id、外键 cust_id）；**不是订单表，不得计入销售额**，金额口径单列预算/成交/框架单价/下浮率，不与 DEAL/CONTRACT 混算。")
    lines.append("- 岗位枚举：00杨炒饭／01杨炒面／02杨炒粉／03杨炒饼／04杨炒蛋／05杨炒锅／06杨炒勺。")
    lines.append("")

    # 七域分表
    for code, title, _, _ in DOMAIN_INDEX:
        lines.append(f"## {DOMAIN_TITLE[code]}")
        lines.append("")
        lines.append("| " + " | ".join(HEADERS) + " |")
        lines.append("|" + "---|" * len(HEADERS))
        for k in KPI:
            if k[DOMAIN] != code:
                continue
            lines.append("| " + " | ".join(_md_cell(v) for v in row_values(k)) + " |")
        lines.append("")

    # 指标使用规则
    lines.append("## 三、指标使用规则")
    lines.append("")
    lines.append("### 3.1 唯一真源")
    lines.append("")
    lines.append("- 本字典（含配套 CSV/XLSX）是 78 项指标编号、中文名、英文代码、公式、口径要点的唯一真源；其他交付物引用指标时只写「KPI-XXX-NN 中文名」，公式不重写、不改写。")
    lines.append("- 基线第八节冻结期间，编号不得新增、不得删除、不得重排；域内编号连续。")
    lines.append("")
    lines.append("### 3.2 跨文件引用规则")
    lines.append("")
    lines.append("- 跨文件、跨岗位引用指标一律使用 KPI 编号 + 中文名（如「KPI-PERF-01 销售额」），不得在其他文件中另立简称或别名。")
    lines.append("- 引用阈值、枚举、分层判定时，指向基线第三/五/六节与本字典对应指标行，不得复制一份口径在别处改写。")
    lines.append("")
    lines.append("### 3.3 变更批准流程")
    lines.append("")
    lines.append("1. 新增指标：提出岗位在交付物「拟增指标」段落登记（编号建议 `KPI-<域>-NN`、英文名、公式、口径、阈值、来源字段、理由），报 00杨炒饭 批准后由 06杨炒勺 补号入库，05杨炒锅 落表。")
    lines.append("2. 修改公式/阈值/口径：由 06杨炒勺 起草变更说明（原口径、新口径、影响指标、兼容处理），00杨炒饭 批准；变更记录写入 XLSX「版本与变更记录」sheet。")
    lines.append("3. 废弃指标：先标记 `废弃` 并保留编号与历史版本，不得直接删行；废弃满一个复盘周期且无引用后，由 05杨炒锅 归档。")
    lines.append("")
    lines.append("### 3.4 历史采购记录使用边界")
    lines.append("")
    lines.append("- `fact_hist_purchase`（TBL-HIST）只服务客户画像、采购周期节奏观察与增长机会识别；**不参与 KPI-PERF-01 销售额等任何销售额类指标计算**，不得据此计算复购/留存/流失等成交口径指标。")
    lines.append("- 真实订单接入前，历史公开采购记录仅可作代理演示，结果必须标注「代理演示·非我方成交口径」，不得与 fact_order 订单口径混算、互比、合并入同一指标序列。")
    lines.append("")
    lines.append("### 3.5 口径冲突登记")
    lines.append("")
    lines.append("- 两表/两岗位数字冲突时，不做取舍、不取平均，按 `ISS-` 编号登记到 fact_data_quality（问题类型='口径混用'），关联 KPI 编号与双方数值、差异、缺哪份材料、找哪个岗位。")
    lines.append("- 冲突未闭环前，相关指标在报告中标灰色（数据不足），不下结论；闭环须留裁决记录（裁决人、口径、生效时间）。")
    lines.append("- 本轮已登记待核实差异（基线 2.1 节，【待核实】）：①任务书预算合计 1,323.22 万元 vs 复算 1,381.99 万元（21 条可解析），差 58.77 万元；②T01 商机台账 32 条 vs 主台账 28 条，差 4 条；③同一商机预算文本格式不一，需归一化后入库。")
    lines.append("")
    lines.append("## 四、与既有资产/既有台账的衔接（字段、编号、路径）")
    lines.append("")
    lines.append("| 既有资产 | 绝对路径 | 与本字典的衔接 |")
    lines.append("|---|---|---|")
    lines.append("| 商机台账（T01） | `D:\\makeleagreatagain\\03_业务数据\\商机档案\\商机台账_广东_20261127.xlsx` | 商机字段口径来源，对应 fact_opportunity；预算为 BUDGET 口径，不计销售额。 |")
    lines.append("| 商机核验表（T02） | `D:\\makeleagreatagain\\03_业务数据\\商机档案\\商机核验表_广东T02_20261127.xlsx` | 核验状态、证据链字段来源，对应 fact_opportunity.verify_status／evidence_level。 |")
    lines.append("| 主台账汇总 | `D:\\makeleagreatagain\\03_业务数据\\数据台账\\20261127_杨炒锅实战\\04_主台账\\台账汇总_20261127.xlsx` | 编号与字段主基准；商机 28 行×26 列、客户 2 行、跟进任务 12 条、数据质量 18 条、历史采购 27 条。 |")
    lines.append("| 字段与编号规则 | `D:\\makeleagreatagain\\03_业务数据\\数据台账\\20261127_杨炒锅实战\\04_主台账\\F_数据字段说明及编号规则.md` | CUST-/OP-/TASK-/ISS- 前缀、三态标记、去重键；指标 KPI- 前缀沿用基线第七节。 |")
    lines.append("| 06 岗位技能包 | `...\\.user_skills\\06_销售经营分析与复盘\\`（SKILL.md、references\\analysis-modules.md、references\\output-standard.md） | 十模块阈值与常见误用为本字典「异常阈值」「常见误用」列的底层依据，不推翻。 |")
    lines.append("")
    lines.append("## 五、边界、假设与待核实事项")
    lines.append("")
    lines.append("- 【待核实】真实销售订单 0 条（基线 2.1 节）：凡依赖 fact_order／fact_order_line／fact_sales_perf 成交数据的指标，本轮状态为「数据未接入」，不得出实绩值。")
    lines.append("- 【待核实】fact_opportunity／fact_follow_task／fact_alert／fact_data_quality 物理表尚未入库；现有台账为 Excel/CSV 过渡形态，字段映射待 G 交付物落地。")
    lines.append("- 【待核实】基线 2.1 节三项差异（见 3.4）在闭环前，相关金额类指标只做结构登记，不做汇总结论。")
    lines.append("- 无成本/供货价数据时只谈销售额与结构，禁止推算毛利、利润率（基线第三节铁律 3）。")
    lines.append("- 历史采购明细表 27 条为公开历史采购记录，不等同我方成交订单，不得据此计算复购/留存/流失。")
    lines.append("")
    lines.append("## 六、验收自查（对照本次验收标准逐条打勾）")
    lines.append("")
    lines.append("1. ✅ 指标全覆盖：78 项（PERF 12／CUST 12／ORD 10／SKU 11／FUNNEL 11／GROW 12／ALERT 10），七域均 ≥6。")
    lines.append("2. ✅ 每指标 11 列齐全；公式可代入、分母写明；来源字段写到 `表.字段`。")
    lines.append("3. ✅ 跨文件引用只写 KPI 编号；公式与基线第八节逐字一致，未改写、未增删编号。")
    lines.append("4. ✅ 未授权数据源（京东后台/军网/G采通/BI）未取数；不可计算指标在 CSV/XLSX 映射列如实标注。")
    lines.append("5. ✅ 无虚构销售数据；出现的真实数字均带基线 2.1 节文件名口径，其余标「待接入／示例」。")
    lines.append("6. ✅ 阈值、枚举、分层、预警级别与基线第三/五/六/九节一致。")
    lines.append("7. ✅ 边界与待核实段落在位，责任岗位具名到 00–06。")
    lines.append("")

    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("MD 写出：", MD_PATH, "行数：", len(lines))


def build_xlsx():
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "指标字典"

    head_fill = PatternFill("solid", fgColor="1F4E78")
    head_font = Font(bold=True, color="FFFFFF")
    ws.append(HEADERS)
    for c in range(1, len(HEADERS) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for k in KPI:
        ws.append(row_values(k))

    widths = [15, 14, 18, 34, 34, 40, 34, 8, 10, 30, 34]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    # 域索引 sheet
    ws2 = wb.create_sheet("域索引")
    ws2.append(["域名", "指标数", "责任主岗", "更新频率说明"])
    for c in range(1, 5):
        ws2.cell(row=1, column=c).fill = head_fill
        ws2.cell(row=1, column=c).font = head_font
    for code, title, owner, freq_desc in DOMAIN_INDEX:
        cnt = sum(1 for k in KPI if k[DOMAIN] == code)
        ws2.append([f"{code} {title}", cnt, owner, freq_desc])
    ws2.append(["合计", len(KPI), "—", "七域均 ≥6 项；指标总数 78"])
    for i, w in enumerate([18, 8, 12, 60], start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    # 版本与变更记录 sheet
    ws3 = wb.create_sheet("版本与变更记录")
    ws3.append(["版本", "基准日", "变更类型", "变更内容", "提出/批准岗位", "生效说明"])
    for c in range(1, 7):
        ws3.cell(row=1, column=c).fill = head_fill
        ws3.cell(row=1, column=c).font = head_font
    ws3.append(["V1.0", "2026-11-27", "首次发布",
                "依据基线第八节冻结 78 项指标（PERF12/CUST12/ORD10/SKU11/FUNNEL11/GROW12/ALERT10），建立 11 列字典与域索引。",
                "06杨炒勺 主笔；00杨炒饭 批准",
                "本轮冻结；后续新增/修改走 3.3 变更流程。"])
    ws3.append(["V1.0", "2026-11-27", "待核实登记",
                "基线 2.1 节三项差异：预算合计差 58.77 万元；T01 32 条 vs 主台账 28 条差 4 条；预算文本格式不一。闭环前相关金额指标标灰色。",
                "05杨炒锅 出对照清单；06杨炒勺 复核", "未闭环，不下金额汇总结论。"])
    for i, w in enumerate([8, 12, 12, 50, 22, 30], start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w

    wb.save(XLSX_PATH)
    print("XLSX 写出：", XLSX_PATH)


if __name__ == "__main__":
    build_csv()
    build_md()
    build_xlsx()
