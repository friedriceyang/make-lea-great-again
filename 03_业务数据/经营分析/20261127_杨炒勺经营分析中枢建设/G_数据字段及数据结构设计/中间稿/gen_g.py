# -*- coding: utf-8 -*-
"""生成 G 交付物：字段级数据字典 xlsx、表关联索引 csv、字段命名与枚举规范 csv。"""
import csv, os, sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schema_def import TABLES

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
G_DIR = os.path.join(ROOT, "G_数据字段及数据结构设计")

HEADERS = ["字段英文名", "中文名", "数据类型", "长度/精度", "必填(Y/N)", "枚举或取值范围",
           "主键/外键", "关联表.字段", "来源系统", "示例值", "对应质检规则ID"]

# ---------- 1. 字段级数据字典 xlsx ----------
wb = openpyxl.Workbook()
wb.remove(wb.active)
head_fill = PatternFill("solid", fgColor="1F4E78")
head_font = Font(bold=True, color="FFFFFF", name="微软雅黑", size=10)
cell_font = Font(name="微软雅黑", size=10)
thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")

for t in TABLES:
    ws = wb.create_sheet(title=t["table_name"])
    ws.append(HEADERS)
    for c in range(1, len(HEADERS) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = head_fill; cell.font = head_font; cell.border = border; cell.alignment = wrap
    for f in t["fields"]:
        ws.append(list(f))
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(HEADERS)):
        for cell in row:
            cell.font = cell_font; cell.border = border; cell.alignment = wrap
    widths = [22, 18, 10, 12, 9, 34, 10, 26, 22, 24, 20]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.freeze_panes = "A2"

xlsx_path = os.path.join(G_DIR, "G_字段级数据字典_20261127.xlsx")
wb.save(xlsx_path)
print("saved:", xlsx_path, "sheets:", len(wb.sheetnames))

# ---------- 2. 表关联索引 csv ----------
REL_HEAD = ["关系ID", "父表", "父字段", "子表", "子字段", "关系类型", "基数", "是否强制", "关联说明", "无关联处理"]
RELATIONS = [
    ["R-01", "dim_customer", "cust_id", "fact_order", "cust_id", "参照关联", "1:N", "强制",
     "订单头必须挂接到已建档客户；客户归并后按归并主体编号关联", "无 dim_customer 记录时订单进入隔离区，先建档/归并再入库，禁止用单位名称硬匹配伪造关联"],
    ["R-02", "fact_order", "order_id", "fact_order_line", "order_id", "参照关联", "1:N", "强制",
     "订单行必须挂接到存在的订单头；一单多行", "订单头不存在时订单行进隔离区，禁止孤儿行入库"],
    ["R-03", "dim_sku", "sku_id", "fact_order_line", "sku_id", "参照关联", "1:N", "强制",
     "订单行 SKU 必须在 SKU 主数据中存在", "SKU 未建档时先补 dim_sku 主数据；型号无法确认时进隔离区并转 1查商品"],
    ["R-04", "dim_customer", "cust_id", "fact_opportunity", "cust_id", "参照关联", "1:N", "非强制",
     "已建档商机回填 cust_id；新线索未建档可留空，cust_name_raw 保留原文", "留空不阻断入库；建档后由 02杨炒粉/05杨炒锅回填，禁止凭简称猜测匹配"],
    ["R-05", "dim_customer", "cust_id", "fact_follow_task", "cust_id", "参照关联", "1:N", "非强制",
     "任务关联客户；纯观察类任务可留空", "留空须在 task_content 注明；不得填写不存在的 CUST 编号"],
    ["R-06", "fact_opportunity", "opp_id", "fact_follow_task", "opp_id", "参照关联", "1:N", "非强制",
     "任务关联商机；与客户无关的任务可留空", "留空须在 task_content 注明；opp_id 不存在进质检台账记关联悬空"],
    ["R-07", "dim_customer", "cust_id", "fact_hist_purchase", "cust_id", "参照关联", "1:N", "强制",
     "历史公开采购记录必须归属到已归并客户主体", "客户未建档时历史记录暂存隔离区；归属主体存疑时按最小主体建档，禁止并入上级单位"],
    ["R-08", "dim_customer", "cust_id", "dim_customer", "parent_cust_id", "自关联", "1:N", "非强制",
     "母子公司、本部与直属单位、分局/支队归并关系；顶层为空", "归并规则未确认前不填 parent_cust_id，按最小主体独立建档"],
    ["R-09", "dim_category", "cat_id", "fact_order_line", "cat_id", "参照关联", "1:N", "非强制",
     "品类主数据待接入；当前品类以 cat_name 文本归类", "品类主数据未接入前不强制校验；未归类 SKU 单列「未分类」"],
    ["R-10", "dim_category", "cat_id", "dim_sku", "cat_id", "参照关联", "1:N", "非强制",
     "SKU 归属品类；品类主数据待接入", "同上，待品类主数据接入后补强制校验"],
    ["R-11", "dim_category", "cat_id", "fact_opportunity", "cat_id", "参照关联", "1:N", "非强制",
     "商机品类归类；品类主数据待接入", "同上"],
    ["R-12", "fact_opportunity", "opp_id", "fact_order", "opp_id", "参照关联", "N:1", "非强制",
     "成交订单可回溯到来源商机；非商机转化订单（直签等）留空", "留空不阻断；不得为凑转化率把订单挂到无关商机"],
    ["R-13", "dim_sales", "sales_id", "fact_order", "sales_id", "参照关联", "1:N", "强制",
     "订单归属销售；销售主数据待接入，当前以 00–06 编制岗位名过渡", "销售主数据接入前以 owner_role 岗位枚举校验；无归属订单进隔离区待派单"],
    ["R-14", "dim_sales", "sales_id", "fact_sales_perf", "sales_id", "参照关联", "1:N", "强制",
     "业绩按期按人汇总；销售主数据待接入", "同上"],
    ["R-15", "dim_sales", "sales_id", "dim_customer", "owner_sales_id", "参照关联", "1:N", "非强制",
     "客户负责销售；未派单为空", "未派单不阻断，标「待00杨炒饭派单」"],
    ["R-16", "多态主表（按 object_type）", "主键", "fact_alert", "object_id", "多态参照", "N:1", "非强制",
     "object_type=customer→dim_customer.cust_id；order→fact_order.order_id；opportunity→fact_opportunity.opp_id；task→fact_follow_task.task_id；sku→dim_sku.sku_id；kpi→指标字典",
     "对象编号在对应表不存在时记关联悬空（灰色预警），不删除预警记录"],
    ["R-17", "无强制外键", "—", "fact_data_quality", "对象编号（样例描述）", "回溯关联", "—", "非强制",
     "质检台账通过 table_name+field_name+sample_desc 回溯业务记录，不设物理外键", "回溯不到原始记录时保留 ISS 编号与样例描述，标【待核实】"],
]

rel_path = os.path.join(G_DIR, "G_表关联索引_20261127.csv")
with open(rel_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(REL_HEAD)
    w.writerows(RELATIONS)
print("saved:", rel_path, "relations:", len(RELATIONS))

# ---------- 3. 字段命名与枚举规范 csv ----------
ENUM_HEAD = ["枚举组名", "值", "中文含义", "适用表.字段"]
ENUMS = [
    # 渠道
    ["channel", "JW", "军网", "fact_order.platform_channel;fact_sales_perf.platform_channel;dim_sku.channel_scope;fact_opportunity.source_channel"],
    ["channel", "JD", "京东慧采/京东自营（含厂直）", "fact_order.platform_channel;fact_sales_perf.platform_channel;dim_sku.channel_scope;fact_opportunity.source_channel"],
    ["channel", "GOV", "政府采购平台", "fact_order.platform_channel;fact_sales_perf.platform_channel;dim_sku.channel_scope;fact_opportunity.source_channel"],
    ["channel", "ENT", "其他企业采购", "fact_order.platform_channel;fact_sales_perf.platform_channel;dim_sku.channel_scope;fact_opportunity.source_channel"],
    ["channel", "DIRECT", "线下直签", "fact_order.platform_channel;fact_sales_perf.platform_channel;dim_sku.channel_scope;fact_opportunity.source_channel"],
    # 金额口径
    ["amt_kind", "BUDGET", "预算（公告预算/最高限价，不计销售额）", "fact_order.amt_kind;fact_sales_perf.amt_kind;fact_opportunity.budget_amt;fact_hist_purchase.amt_kind_tag"],
    ["amt_kind", "DEAL", "成交额（中标/成交价，可计销售额）", "fact_order.amt_kind;fact_sales_perf.amt_kind;fact_hist_purchase.amt_kind_tag"],
    ["amt_kind", "CONTRACT", "合同额（已签合同金额，与 DEAL 不混用）", "fact_order.amt_kind;fact_sales_perf.amt_kind"],
    ["amt_kind", "FRAME_UNIT", "框架单价（不得乘数量冒充合同额）", "fact_hist_purchase.amt_kind_tag"],
    ["amt_kind", "DISCOUNT", "下浮率（相对基准价折扣率，不计销售额）", "fact_hist_purchase.amt_kind_tag"],
    ["amt_kind", "QUOTE", "报价（我方对外报价，不计销售额）", "fact_order.amt_kind"],
    # 订单状态
    ["deliver_status", "待发货", "订单已受理待发货", "fact_order.deliver_status"],
    ["deliver_status", "在途", "已发货配送中", "fact_order.deliver_status"],
    ["deliver_status", "已签收", "客户已签收", "fact_order.deliver_status"],
    ["deliver_status", "已取消", "订单取消（须填 cancel_reason）", "fact_order.deliver_status"],
    ["deliver_status", "已退货", "发生退货/退款（return_flag=Y）", "fact_order.deliver_status"],
    # 任务状态
    ["exec_status", "未开始", "任务已派单尚未启动", "fact_follow_task.exec_status;fact_alert.alert_status"],
    ["exec_status", "进行中", "任务执行中", "fact_follow_task.exec_status"],
    ["exec_status", "已完成", "任务完成并回填成果", "fact_follow_task.exec_status"],
    ["exec_status", "已搁置", "任务暂停搁置", "fact_follow_task.exec_status"],
    ["exec_status", "已取消", "任务取消", "fact_follow_task.exec_status"],
    # 商机等级
    ["opp_grade", "A", "A 级优先跟进", "fact_opportunity.opp_grade"],
    ["opp_grade", "B", "B 级跟踪", "fact_opportunity.opp_grade"],
    ["opp_grade", "C", "C 级观察", "fact_opportunity.opp_grade"],
    ["opp_grade", "D", "D 级排除", "fact_opportunity.opp_grade"],
    ["opp_grade", "E", "E 级过期", "fact_opportunity.opp_grade"],
    # 商机状态
    ["opp_status", "有效-优先跟进", "A 级在招、优先投入", "fact_opportunity.opp_status"],
    ["opp_status", "有效-跟踪核实", "信息待复核、保持跟踪", "fact_opportunity.opp_status"],
    ["opp_status", "有效-潜在观察", "背景留存/潜在观察", "fact_opportunity.opp_status"],
    ["opp_status", "排除", "D 级排除出有效池", "fact_opportunity.opp_status"],
    ["opp_status", "过期存档", "E 级过期归档", "fact_opportunity.opp_status"],
    # 预警级别
    ["alert_level", "红色", "立即处理（24h 内定责到岗）", "fact_alert.alert_level"],
    ["alert_level", "橙色", "优先处理（3 个工作日内出方案）", "fact_alert.alert_level"],
    ["alert_level", "黄色", "持续关注（本周内纳入跟进）", "fact_alert.alert_level"],
    ["alert_level", "灰色", "数据不足（先补数，不下结论）", "fact_alert.alert_level"],
    # 岗位
    ["owner_role", "00杨炒饭", "销售作战指挥官", "dim_customer.owner_sales_id;fact_opportunity.owner_role;fact_follow_task.owner_role;fact_alert.owner_role;fact_data_quality.owner_role"],
    ["owner_role", "01杨炒面", "商机获客专员", "fact_opportunity.owner_role;fact_follow_task.owner_role;fact_alert.owner_role;fact_data_quality.owner_role"],
    ["owner_role", "02杨炒粉", "客户研究员", "fact_follow_task.owner_role;fact_alert.owner_role;fact_data_quality.owner_role"],
    ["owner_role", "03杨炒饼", "销售策略师", "fact_opportunity.owner_role;fact_follow_task.owner_role;fact_alert.owner_role;fact_data_quality.owner_role"],
    ["owner_role", "04杨炒蛋", "订单交付专员", "fact_follow_task.owner_role;fact_alert.owner_role;fact_data_quality.owner_role"],
    ["owner_role", "05杨炒锅", "数据台账专员", "fact_data_quality.owner_role"],
    ["owner_role", "06杨炒勺", "销售复盘专员", "fact_alert.owner_role;fact_data_quality.owner_role"],
    # 客户分层
    ["cust_tier", "A", "A 核心战略", "dim_customer.cust_tier"],
    ["cust_tier", "B", "B 高潜增长", "dim_customer.cust_tier"],
    ["cust_tier", "C", "C 稳定维护", "dim_customer.cust_tier"],
    ["cust_tier", "D", "D 低活跃/风险", "dim_customer.cust_tier"],
    # 客户状态
    ["cust_status", "有效", "在档有效客户", "dim_customer.cust_status"],
    ["cust_status", "合并", "已并入上级/归并主体", "dim_customer.cust_status"],
    ["cust_status", "作废", "作废保留编号不删行", "dim_customer.cust_status"],
    # 证据等级
    ["evidence_level", "A", "事实·A：公告/官网正式文件", "dim_customer.evidence_level;fact_order.evidence_level;fact_opportunity.evidence_level;fact_hist_purchase.evidence_level"],
    ["evidence_level", "B", "事实·B：政务公开/决算/官方新闻", "dim_customer.evidence_level;fact_order.evidence_level;fact_opportunity.evidence_level;fact_hist_purchase.evidence_level"],
    ["evidence_level", "待核实", "证据不足待核实", "dim_customer.evidence_level;fact_order.evidence_level;fact_opportunity.evidence_level;fact_hist_purchase.evidence_level"],
    # 其他辅助枚举
    ["verify_status", "已核验（详情页）", "详情页已核验", "fact_opportunity.verify_status"],
    ["verify_status", "摘要定级待复核", "摘要定级待复核", "fact_opportunity.verify_status"],
    ["verify_status", "列表摘要未核验", "列表摘要未核验", "fact_opportunity.verify_status"],
    ["verify_status", "存档未核验", "存档未核验", "fact_opportunity.verify_status"],
    ["purchase_method", "公开招标", "公开招标", "fact_opportunity.purchase_method"],
    ["purchase_method", "邀请招标", "邀请招标", "fact_opportunity.purchase_method"],
    ["purchase_method", "竞争性磋商", "竞争性磋商", "fact_opportunity.purchase_method"],
    ["purchase_method", "协议比价（框采）", "协议比价（框采）", "fact_opportunity.purchase_method"],
    ["purchase_method", "框架协议征集", "框架协议征集", "fact_opportunity.purchase_method"],
    ["purchase_method", "二次竞价", "二次竞价", "fact_opportunity.purchase_method"],
    ["purchase_method", "网上商城反拍", "网上商城反拍", "fact_opportunity.purchase_method"],
    ["purchase_method", "待核实", "采购方式待核实", "fact_opportunity.purchase_method"],
    ["task_priority", "高", "高优先级", "fact_follow_task.task_priority"],
    ["task_priority", "中", "中优先级", "fact_follow_task.task_priority"],
    ["task_priority", "低", "低优先级", "fact_follow_task.task_priority"],
    ["alert_status", "未处理", "预警尚未响应", "fact_alert.alert_status"],
    ["alert_status", "处理中", "预警处置中", "fact_alert.alert_status"],
    ["alert_status", "已关闭", "预警复核关闭", "fact_alert.alert_status"],
    ["alert_status", "保留观察", "保留观察不关闭", "fact_alert.alert_status"],
    ["issue_status", "待处理", "问题待处理", "fact_data_quality.issue_status"],
    ["issue_status", "处理中", "问题处理中", "fact_data_quality.issue_status"],
    ["issue_status", "已闭环", "问题已闭环", "fact_data_quality.issue_status"],
    ["issue_status", "保留观察", "问题保留观察", "fact_data_quality.issue_status"],
    ["issue_type", "缺失字段", "必填字段缺失", "fact_data_quality.issue_type"],
    ["issue_type", "真实性风险", "真实性存疑", "fact_data_quality.issue_type"],
    ["issue_type", "重复风险", "主键/业务键重复", "fact_data_quality.issue_type"],
    ["issue_type", "关联悬空", "外键参照缺失", "fact_data_quality.issue_type"],
    ["issue_type", "截止时间异常", "截止时间/日期矛盾", "fact_data_quality.issue_type"],
    ["issue_type", "口径混用", "金额/统计口径混用", "fact_data_quality.issue_type"],
    ["severity", "致命", "阻断入库", "fact_data_quality.severity"],
    ["severity", "严重", "退回补录", "fact_data_quality.severity"],
    ["severity", "一般", "留痕放行", "fact_data_quality.severity"],
    ["severity", "提示", "仅提示", "fact_data_quality.severity"],
    ["stage", "线索", "线索阶段", "fact_opportunity.stage"],
    ["stage", "有效商机", "有效商机阶段", "fact_opportunity.stage"],
    ["stage", "客户接触", "客户接触阶段", "fact_opportunity.stage"],
    ["stage", "需求确认", "需求确认阶段", "fact_opportunity.stage"],
    ["stage", "报价", "报价阶段", "fact_opportunity.stage"],
    ["stage", "成交", "成交阶段", "fact_opportunity.stage"],
    ["stage", "交付", "交付阶段", "fact_opportunity.stage"],
    ["stage", "复购", "复购阶段", "fact_opportunity.stage"],
    ["sku_status", "在售", "可售", "dim_sku.sku_status"],
    ["sku_status", "停售", "停售保留记录", "dim_sku.sku_status"],
    ["sku_status", "缺货", "缺货待补", "dim_sku.sku_status"],
    ["sku_status", "待核", "信息待核实", "dim_sku.sku_status"],
]

enum_path = os.path.join(G_DIR, "G_字段命名与枚举规范_20261127.csv")
with open(enum_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(ENUM_HEAD)
    w.writerows(ENUMS)
print("saved:", enum_path, "enums:", len(ENUMS))
