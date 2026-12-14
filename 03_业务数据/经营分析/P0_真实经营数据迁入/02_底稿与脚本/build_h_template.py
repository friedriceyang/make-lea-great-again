# -*- coding: utf-8 -*-
"""H 交付物：真实订单导入模板（基线字段为准；本轮空表，仅模板与字段说明）。"""
import os, csv
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

P0 = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入"
H_XLSX = os.path.join(P0, "H_真实订单导入模板.xlsx")

# (模板列名, 基线字段, 必填, 类型/枚举, 金额口径, 空值规则与说明)
COLUMNS = [
    ("订单编号", "order_id", "Y", "ORD-+渠道码+8位日期+4位序号，主键", "—", "入库前由 05杨炒锅分配；禁止空值"),
    ("平台订单号", "order_no_platform", "Y", "平台原始订单号，业务唯一键", "—", "JW/JD 同单按此键去重（QC-UNI-03）"),
    ("订单日期", "order_date", "Y", "DATE YYYY-MM-DD", "—", "不晚于基准日；不可留空、不得用公告日期顶替"),
    ("客户名称", "cust_name", "Y", "单位全称原文", "—", "须可归并到 dim_customer.cust_id；匹配不上留空登记 QC-CON-04"),
    ("客户交易主体", "cust_id", "Y", "CUST-+3位顺序号，外键", "—", "必须在 dim_customer 中存在；未建档不得伪造关联"),
    ("商品SKU", "sku_id", "Y", "SKU 编号，外键", "—", "必须在 dim_sku 中存在；待 SKU 主数据接入"),
    ("商品名称", "sku_name", "Y", "商品全称原文", "—", "与 dim_sku 一致"),
    ("商品数量", "qty", "Y", "DECIMAL >0", "—", "单位混装先折算最小销售单位"),
    ("计量单位", "unit", "Y", "件/套/箱/包等", "—", "与 dim_sku.unit 一致"),
    ("单价", "unit_price", "Y", "DECIMAL(14,4) ≥0，元", "DEAL/CONTRACT 口径", "禁止填含单位字符串"),
    ("行金额", "line_amt", "Y", "DECIMAL(14,2) = round(qty×unit_price,2)，元", "DEAL/CONTRACT", "与数量×单价勾稽（QC-CON-08）"),
    ("销售金额", "order_amt", "Y", "DECIMAL(14,2) ≥0，元", "口径 amt_kind 锁定 DEAL 或 CONTRACT", "订单头金额=本行金额合计；预算/报价/框架单价/下浮率禁止填入"),
    ("金额口径", "amt_kind", "Y", "DEAL/CONTRACT（业绩二选一，不混）", "DEAL/CONTRACT", "BUDGET/FRAME_UNIT/DISCOUNT/QUOTE 不得进入订单表"),
    ("订单状态", "deliver_status", "Y", "待发货/在途/已签收/已取消/已退货", "—", "退货单列标记 return_flag；取消须填取消原因"),
    ("销售渠道", "platform_channel", "Y", "JW/JD/GOV/ENT/DIRECT", "—", "厂直自营与慧采归并 JD；枚举外取值退回"),
    ("销售人员", "sales_id", "Y", "sales_id，归属 00–06 编制", "—", "服务商账号不等于 sales_id，须先映射到具名岗位"),
    ("成本字段（可选，权限控制）", "cost_amt", "N", "DECIMAL(14,2)，元；涉敏权限受控", "成本口径", "无真实成本记空；禁止用供货价/控价反推成本"),
    ("毛利字段（基于真实成本计算）", "gross_profit", "N", "DECIMAL(14,2)，元 = 销售金额−真实成本", "毛利口径", "成本未接入前记空；禁止估算毛利"),
    ("关联商机编号", "opp_id", "N", "OP-YYYYMMDD-+3位", "—", "成交自商机转化时回填；可空"),
    ("项目编号", "project_no", "N", "招标/项目公告编号原文", "—", "无则空"),
    ("数据来源", "data_source", "Y", "京东后台/军网/G采通/BI/人工录入", "—", "每条记录可回溯来源系统"),
    ("数据更新时间", "updated_at", "Y", "DATETIME YYYY-MM-DD HH:MM:SS", "—", "系统写入入库/更新时间戳"),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "订单导入模板"
hdr_fill = PatternFill("solid", fgColor="1F4E79")
hdr_font = Font(bold=True, color="FFFFFF")
for j, (name, *_ ) in enumerate(COLUMNS, 1):
    c = ws.cell(row=1, column=j, value=name)
    c.fill = hdr_fill; c.font = hdr_font; c.alignment = Alignment(wrap_text=True, vertical="center")
ws.freeze_panes = "A2"
# 一行示例留空（示例值不代表真实成交）
ws.append([""] * len(COLUMNS))

ws2 = wb.create_sheet("字段说明与口径")
notes = [["模板列名", "基线字段", "必填", "类型/枚举", "金额口径", "空值规则与说明"]]
for col in COLUMNS:
    notes.append(list(col))
for r in notes:
    ws2.append(r)
for j in range(1, 7):
    ws2.cell(row=1, column=j).fill = hdr_fill
    ws2.cell(row=1, column=j).font = hdr_font

# 口径红线页
ws3 = wb.create_sheet("口径红线")
red_lines = [
    ["序号", "规则"],
    ["1", "订单表只录真实成交订单；预算(BUDGET)、报价(QUOTE)、框架单价(FRAME_UNIT)、下浮率(DISCOUNT)、合同框架价一律不入订单金额。"],
    ["2", "历史公开采购记录在 fact_hist_purchase 表，禁止汇总为销售额，禁止与订单金额混算（QC-VAL-16）。"],
    ["3", "未授权系统（京东后台/军网/G采通/BI）取数前，本模板不得填入任何金额；空值记空，禁止填 0 或估算。"],
    ["4", "成本/毛利字段权限受控；无真实成本来源时记空，不得用挂网价、控价、报价反推成本。"],
    ["5", "客户按归并规则建档；不按名称相似性合并；分局/支队等实际采购主体保留独立交易记录。"],
    ["6", "枚举取值以冻结基线为准；枚举外取值退回补录，不自行造枚举。"],
]
for r in red_lines:
    ws3.append(r)
ws3.cell(row=1, column=1).fill = hdr_fill; ws3.cell(row=1, column=1).font = hdr_font
ws3.cell(row=1, column=2).fill = hdr_fill; ws3.cell(row=1, column=2).font = hdr_font

wb.save(H_XLSX)

# 同步一份 CSV 版本（纯数据表头）
H_CSV = os.path.join(P0, "H_真实订单导入模板.csv")
with open(H_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow([c[0] for c in COLUMNS])
print("H template:", H_XLSX, "| cols:", len(COLUMNS))
