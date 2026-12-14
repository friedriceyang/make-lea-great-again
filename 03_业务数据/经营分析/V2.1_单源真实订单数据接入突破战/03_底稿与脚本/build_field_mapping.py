# -*- coding: utf-8 -*-
"""
生成 C_字段映射表.csv（V2.1 根目录）。
覆盖 JW/JD 订单头、明细、客户、SKU 各字段；状态：已映射 / 待映射 / 不入库。
无基线承接的字段登记待映射并写明原因；脚本末尾对照原始字段集做覆盖率自检。
"""
import csv
import json
import os
import sys

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
RAW = os.path.join(ROOT, "01_原始数据")
OUT = os.path.join(ROOT, "C_字段映射表.csv")

# (源文件, 源字段, 基线表, 基线字段, 映射状态, 待映射原因)
ROWS = [
    # ---------- JW 订单头 jw_orders_raw.json ----------
    ("jw_orders_raw.json", "id", "fact_order", "order_id", "已映射", "内部分配 ORD-JW-<id>，主键唯一"),
    ("jw_orders_raw.json", "targetOrderCode", "fact_order", "order_no_platform", "已映射", "业务唯一键；active/取消重开同码允许重复"),
    ("jw_orders_raw.json", "（常量 JW）", "fact_order", "platform_channel", "已映射", "渠道枚举 JW"),
    ("jw_orders_raw.json", "name", "dim_customer", "cust_name", "已映射", "联系人归并键之一（name,phone）；联系人层级，非成交主体"),
    ("jw_orders_raw.json", "phone", "dim_customer", "cust_short_name", "已映射", "联系人归并键之一；原值留档，含分机后缀不截取"),
    ("jw_orders_raw.json", "orderTime", "fact_order", "order_date", "已映射", "本地时间取日期；1 条为空留空并进 F 清单"),
    ("jw_orders_raw.json", "deliveryTime", "fact_order", "sign_date", "已映射", "有值取日期；空则留空"),
    ("jw_orders_raw.json", "orderPrice", "fact_order", "order_amt", "已映射", "字符串→元，2 位小数；amt_kind=DEAL"),
    ("jw_orders_raw.json", "state", "fact_order", "deliver_status", "已映射", "10/30→待发货；20/40→在途；50→已签收；-10→已取消；60/其他→待核实"),
    ("jw_orders_raw.json", "salesReturnFlag", "fact_order", "return_flag", "已映射", "1→Y，0/空→N；returnState 1/2 不解释为退货"),
    ("jw_orders_raw.json", "salespersonId", "fact_order", "sales_id", "已映射", "原值 110 留档；dim_sales 未接入，关联待映射"),
    ("jw_orders_raw.json", "address", "contact_raw_snapshot.json", "address", "待映射", "收货地址无基线字段承接；落快照留痕，省/市前缀解析入 dim_customer"),
    ("jw_orders_raw.json", "projectName", "contact_raw_snapshot.json", "projectName", "待映射", "项目名不填入 project_no（无公告编号对应）；落快照，D 表登记待映射"),
    ("jw_orders_raw.json", "projectId", "contact_raw_snapshot.json", "projectId", "待映射", "项目主数据未建，无基线字段承接"),
    ("jw_orders_raw.json", "returnState", "order_flag_snapshot.json", "returnState", "待映射", "1/2 字典未取到，标【待核实】，禁止臆造含义；原始值落订单级快照，不入基线表"),
    ("jw_orders_raw.json", "payBackState", "（不入库）", "", "待映射", "回款状态无基线字段承接；ar_due_date/ar_paid_date 无来源留空"),
    ("jw_orders_raw.json", "servicePrice", "（不入库）", "", "待映射", "服务费口径，基线无对应费用字段；成本口径未授权前不核算"),
    ("jw_orders_raw.json", "sourceType", "（不入库）", "", "待映射", "来源类型枚举未取到，无基线字段承接"),
    ("jw_orders_raw.json", "returnState/sourceType 等状态枚举", "（不入库）", "", "待映射", "需 02杨炒粉/06杨炒勺 补字典后再映射"),
    ("jw_orders_raw.json", "logisticsNo", "（不入库）", "", "不入库", "物流单号无基线表承接，本轮不入库存档"),
    ("jw_orders_raw.json", "logisticsCompany", "（不入库）", "", "不入库", "物流公司无基线表承接"),
    ("jw_orders_raw.json", "logisticsCompanyCode", "（不入库）", "", "不入库", "物流公司编码无基线表承接"),
    ("jw_orders_raw.json", "logisticsState", "（不入库）", "", "不入库", "物流轨迹状态无基线字段承接"),
    ("jw_orders_raw.json", "deliveryState", "（不入库）", "", "不入库", "配送状态无基线字段承接"),
    ("jw_orders_raw.json", "deliveryType", "（不入库）", "", "不入库", "配送类型无基线字段承接"),
    ("jw_orders_raw.json", "logistics", "（不入库）", "", "不入库", "物流扩展对象无基线字段承接"),
    ("jw_orders_raw.json", "leiPhone", "（不入库）", "", "待映射", "联系人备用电话，无基线字段承接"),
    ("jw_orders_raw.json", "targetPlatformId", "（不入库）", "", "待映射", "下单平台主体未建档，无基线字段承接"),
    ("jw_orders_raw.json", "targetPlatformName", "contact_raw_snapshot.json", "targetPlatformName", "待映射", "平台主体名称落快照；主体档案未建"),
    ("jw_orders_raw.json", "memo", "（不入库）", "", "待映射", "订单备注无基线字段承接"),
    ("jw_orders_raw.json", "tlwOrderId", "（不入库）", "", "不入库", "妥了网内部单号，无基线字段承接"),
    ("jw_orders_raw.json", "applyId", "（不入库）", "", "不入库", "售后申请单 id，无基线字段承接"),
    ("jw_orders_raw.json", "salesReturnFinishFlag", "order_flag_snapshot.json", "salesReturnFinishFlag", "待映射", "退货完成标记字典未核实；finishFlag=1 共 75 单落订单级快照，return_flag 暂保持 N，待售后口径核实后回填"),
    ("jw_orders_raw.json", "salesReturnState", "（不入库）", "", "不入库", "退货流程状态，无基线字段承接"),
    ("jw_orders_raw.json", "autoAllocation", "（不入库）", "", "不入库", "自动分配标记，无基线字段承接"),
    ("jw_orders_raw.json", "salesperson", "（不入库）", "", "不入库", "与 salespersonId 冗余，姓名以 dim_sales 接入后为准"),
    ("jw_orders_raw.json", "（无来源）", "fact_order", "promise_days/tax_amt/cancel_reason/ar_due_date/ar_paid_date/opp_id/project_no", "待映射", "本轮无源，留空；取消单原因未提供，F 清单登记"),

    # ---------- JD 订单头 jd_orders_raw.jsonl ----------
    ("jd_orders_raw.jsonl", "id", "fact_order", "order_id", "已映射", "内部分配 ORD-JD-<id>；jsonl 6160 行按 id 去重后 4360"),
    ("jd_orders_raw.jsonl", "jdOrderId", "fact_order", "order_no_platform", "已映射", "业务唯一键"),
    ("jd_orders_raw.jsonl", "（常量 JD）", "fact_order", "platform_channel", "已映射", "渠道枚举 JD"),
    ("jd_orders_raw.jsonl", "jdReciverName", "dim_customer", "cust_name", "已映射", "联系人归并键之一（jdReciverName,mobile）"),
    ("jd_orders_raw.jsonl", "mobile", "dim_customer", "cust_short_name", "已映射", "联系人归并键之一；原值留档，分机后缀不截取"),
    ("jd_orders_raw.jsonl", "orderTime", "fact_order", "order_date", "已映射", "UTC ISO→东八区 +8 后取日期"),
    ("jd_orders_raw.jsonl", "orderFinishTime", "fact_order", "sign_date", "已映射", "有值取日期；空则留空"),
    ("jd_orders_raw.jsonl", "orderPrice", "fact_order", "order_amt", "已映射", "数值→元，2 位小数；amt_kind=DEAL"),
    ("jd_orders_raw.jsonl", "state", "fact_order", "deliver_status", "已映射", "10/30→待发货；20/40→在途；50→已签收；-10→已取消；60/其他→待核实"),
    ("jd_orders_raw.jsonl", "salesReturnFlag", "fact_order", "return_flag", "已映射", "1→Y，0/空→N"),
    ("jd_orders_raw.jsonl", "salesPersonId", "fact_order", "sales_id", "已映射", "原值 110 留档；dim_sales 未接入"),
    ("jd_orders_raw.jsonl", "detailAddress", "contact_raw_snapshot.json", "address", "待映射", "收货地址无基线字段承接；落快照"),
    ("jd_orders_raw.jsonl", "email", "contact_raw_snapshot.json", "email", "待映射", "邮箱无基线字段承接；落快照"),
    ("jd_orders_raw.jsonl", "serverCompanyName", "contact_raw_snapshot.json", "serverCompanyName", "待映射", "服务商公司名称无基线字段承接；落快照"),
    ("jd_orders_raw.jsonl", "realServiceProviderName", "contact_raw_snapshot.json", "realServiceProviderName", "待映射", "实际服务商名称无基线字段承接；落快照"),
    ("jd_orders_raw.jsonl", "shopName", "contact_raw_snapshot.json", "shopName", "待映射", "店铺名无基线字段承接；落快照"),
    ("jd_orders_raw.jsonl", "shopId", "contact_raw_snapshot.json", "shopId", "待映射", "店铺 id 无基线字段承接"),
    ("jd_orders_raw.jsonl", "serverShopId", "contact_raw_snapshot.json", "serverShopId", "待映射", "服务商店铺 id 无基线字段承接"),
    ("jd_orders_raw.jsonl", "projectName", "contact_raw_snapshot.json", "projectName", "待映射", "项目名不填入 project_no；落快照"),
    ("jd_orders_raw.jsonl", "projectId", "contact_raw_snapshot.json", "projectId", "待映射", "项目主数据未建"),
    ("jd_orders_raw.jsonl", "purchasePrice", "sku_cost_snapshot.json", "purchasePrice", "待映射", "采购成本口径未授权核实；不录入供货价、不算毛利，原始值落快照"),
    ("jd_orders_raw.jsonl", "settleState", "（不入库）", "", "待映射", "结算状态无基线字段承接"),
    ("jd_orders_raw.jsonl", "payState", "（不入库）", "", "待映射", "支付状态无基线字段承接"),
    ("jd_orders_raw.jsonl", "sourceType", "（不入库）", "", "待映射", "来源类型枚举未取到"),
    ("jd_orders_raw.jsonl", "paymentPrice", "（不入库）", "", "待映射", "实付金额口径，基线无对应字段"),
    ("jd_orders_raw.jsonl", "payablePrice", "（不入库）", "", "待映射", "应付金额口径，基线无对应字段"),
    ("jd_orders_raw.jsonl", "paymentType", "（不入库）", "", "待映射", "支付方式无基线字段承接"),
    ("jd_orders_raw.jsonl", "payChannel", "（不入库）", "", "待映射", "支付渠道无基线字段承接"),
    ("jd_orders_raw.jsonl", "payTime", "（不入库）", "", "待映射", "支付时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "payType", "（不入库）", "", "待映射", "支付类型无基线字段承接"),
    ("jd_orders_raw.jsonl", "paymentTime", "（不入库）", "", "待映射", "支付时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "serviceCharge", "（不入库）", "", "待映射", "服务费口径，基线无对应费用字段"),
    ("jd_orders_raw.jsonl", "serviceRatio", "（不入库）", "", "待映射", "服务费率口径，基线无对应字段"),
    ("jd_orders_raw.jsonl", "siCollectionAmount", "（不入库）", "", "待映射", "代收/分成金额口径，未授权核算"),
    ("jd_orders_raw.jsonl", "totalDiscount", "（不入库）", "", "待映射", "整单折扣无基线字段承接；行折扣率 discount_rate 记 0"),
    ("jd_orders_raw.jsonl", "freight", "（不入库）", "", "待映射", "运费无基线字段承接"),
    ("jd_orders_raw.jsonl", "cancelTime", "（不入库）", "", "待映射", "取消时间无基线字段承接；cancel_reason 留空登记"),
    ("jd_orders_raw.jsonl", "deliveryTime", "（不入库）", "", "待映射", "发货时间节点无基线字段承接"),
    ("jd_orders_raw.jsonl", "orderDistributionTime", "（不入库）", "", "待映射", "派单时间节点无基线字段承接"),
    ("jd_orders_raw.jsonl", "outStockTime", "（不入库）", "", "待映射", "出库时间节点无基线字段承接"),
    ("jd_orders_raw.jsonl", "latestDeliveryTime", "（不入库）", "", "待映射", "承诺最晚送达时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "logisticsNo", "（不入库）", "", "不入库", "物流单号无基线表承接"),
    ("jd_orders_raw.jsonl", "logisticsCompany", "（不入库）", "", "不入库", "物流公司无基线表承接"),
    ("jd_orders_raw.jsonl", "logisticsCompanyCode", "（不入库）", "", "不入库", "物流公司编码无基线表承接"),
    ("jd_orders_raw.jsonl", "incomeLogisticsCompany", "（不入库）", "", "不入库", "退货/收入物流商无基线表承接"),
    ("jd_orders_raw.jsonl", "incomeLogisticsCompanyCode", "（不入库）", "", "不入库", "退货物流商编码无基线表承接"),
    ("jd_orders_raw.jsonl", "incomeLogisticsData", "（不入库）", "", "不入库", "退货物流扩展数据无基线表承接"),
    ("jd_orders_raw.jsonl", "incomeLogisticsNo", "（不入库）", "", "不入库", "退货物流单号无基线表承接"),
    ("jd_orders_raw.jsonl", "incomeUploadtime", "（不入库）", "", "不入库", "退货物流上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "incomeUrl", "（不入库）", "", "不入库", "回传凭证 URL 无基线字段承接"),
    ("jd_orders_raw.jsonl", "buyerMemo", "（不入库）", "", "待映射", "买家备注无基线字段承接"),
    ("jd_orders_raw.jsonl", "serverMemo", "（不入库）", "", "待映射", "服务商备注无基线字段承接"),
    ("jd_orders_raw.jsonl", "entrustRemark", "（不入库）", "", "待映射", "委托备注无基线字段承接"),
    ("jd_orders_raw.jsonl", "aiUploadSignRemark", "（不入库）", "", "不入库", "AI 签收备注无基线字段承接"),
    ("jd_orders_raw.jsonl", "aiUploadSignTime", "（不入库）", "", "不入库", "AI 签收时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "contractCode", "（不入库）", "", "待映射", "合同编号无基线表承接"),
    ("jd_orders_raw.jsonl", "contractType", "（不入库）", "", "待映射", "合同类型无基线表承接"),
    ("jd_orders_raw.jsonl", "contractUploadTime", "（不入库）", "", "不入库", "合同上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "contractUrl", "（不入库）", "", "待映射", "合同链接无基线表承接"),
    ("jd_orders_raw.jsonl", "electronicContractUrl", "（不入库）", "", "待映射", "电子合同链接无基线表承接"),
    ("jd_orders_raw.jsonl", "purchaseContractUploadtime", "（不入库）", "", "不入库", "采购合同上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "purchaseContractUrl", "（不入库）", "", "待映射", "采购合同链接无基线表承接"),
    ("jd_orders_raw.jsonl", "invoiceList", "（不入库）", "", "待映射", "发票明细无基线表承接"),
    ("jd_orders_raw.jsonl", "invoiceListUrls", "（不入库）", "", "待映射", "发票影像链接无基线表承接"),
    ("jd_orders_raw.jsonl", "incomingTicketState", "（不入库）", "", "待映射", "收票状态无基线字段承接"),
    ("jd_orders_raw.jsonl", "consumerType", "（不入库）", "", "待映射", "客户类型未取字典，dim_customer.cust_type 暂记其他"),
    ("jd_orders_raw.jsonl", "userPin", "（不入库）", "", "不入库", "京东用户 pin，无基线字段承接"),
    ("jd_orders_raw.jsonl", "jdBuyerName", "（不入库）", "", "待映射", "下单账号名称，与收货人不同，无基线字段承接"),
    ("jd_orders_raw.jsonl", "platformId", "（不入库）", "", "不入库", "平台 id 无基线字段承接"),
    ("jd_orders_raw.jsonl", "orderId", "（不入库）", "", "不入库", "内部订单 id，与主键 id 冗余"),
    ("jd_orders_raw.jsonl", "jdOrderIdList", "（不入库）", "", "不入库", "拆单子单号列表，无基线字段承接"),
    ("jd_orders_raw.jsonl", "contactMobile", "（不入库）", "", "待映射", "联系电话冗余字段，归并以 mobile 为准"),
    ("jd_orders_raw.jsonl", "entrustId", "（不入库）", "", "待映射", "委托单 id 无基线字段承接"),
    ("jd_orders_raw.jsonl", "relationFilingIds", "（不入库）", "", "不入库", "关联备案 id 列表无基线字段承接"),
    ("jd_orders_raw.jsonl", "rpaResult", "（不入库）", "", "不入库", "RPA 抓取结果扩展字段"),
    ("jd_orders_raw.jsonl", "rpaStatus", "（不入库）", "", "不入库", "RPA 状态扩展字段"),
    ("jd_orders_raw.jsonl", "salesPersonName", "（不入库）", "", "不入库", "与 salesPersonId 冗余"),
    ("jd_orders_raw.jsonl", "salesReturnFinishFlag", "order_flag_snapshot.json", "salesReturnFinishFlag", "待映射", "退货完成标记字典未核实；finishFlag=1 共 50 单落订单级快照，return_flag 暂保持 N，待售后口径核实后回填"),
    ("jd_orders_raw.jsonl", "selfSupplyFlag", "（不入库）", "", "不入库", "自供标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "serverName", "（不入库）", "", "待映射", "服务商联系人，落快照口径待裁决"),
    ("jd_orders_raw.jsonl", "serverUserId", "（不入库）", "", "不入库", "服务商用户 id 无基线字段承接"),
    ("jd_orders_raw.jsonl", "settleType", "（不入库）", "", "待映射", "结算类型无基线字段承接"),
    ("jd_orders_raw.jsonl", "siConfirmation", "（不入库）", "", "不入库", "分成确认标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "siConfirmationDate", "（不入库）", "", "不入库", "分成确认日期无基线字段承接"),
    ("jd_orders_raw.jsonl", "signCertificateStatus", "（不入库）", "", "不入库", "签收凭证状态无基线字段承接"),
    ("jd_orders_raw.jsonl", "signDeadline", "（不入库）", "", "待映射", "签收期限无基线字段承接"),
    ("jd_orders_raw.jsonl", "signDeadlineSource", "（不入库）", "", "不入库", "签收期限来源无基线字段承接"),
    ("jd_orders_raw.jsonl", "signReceiptUploadTime", "（不入库）", "", "不入库", "签收回单上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "signRejectReason", "（不入库）", "", "待映射", "签收驳回原因无基线字段承接"),
    ("jd_orders_raw.jsonl", "receiptPicUploadTime", "（不入库）", "", "不入库", "回单图片上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "receiptUploadTime", "（不入库）", "", "不入库", "回单上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "receiptUrlList", "（不入库）", "", "待映射", "回单影像列表无基线表承接"),
    ("jd_orders_raw.jsonl", "deliveryNoteList", "（不入库）", "", "不入库", "发货备注列表无基线字段承接"),
    ("jd_orders_raw.jsonl", "deliveryReceiptUploadTime", "（不入库）", "", "不入库", "发货回单上传时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "needSignCertificate", "（不入库）", "", "不入库", "是否需签收凭证标记"),
    ("jd_orders_raw.jsonl", "isAiUploadSign", "（不入库）", "", "不入库", "AI 签收标记"),
    ("jd_orders_raw.jsonl", "isCheckAndAccept", "（不入库）", "", "不入库", "验收标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "itemCount", "（不入库）", "", "不入库", "商品件数冗余统计字段"),
    ("jd_orders_raw.jsonl", "jdExtInfo", "（不入库）", "", "不入库", "京东扩展信息对象"),
    ("jd_orders_raw.jsonl", "allowDirectShipment", "（不入库）", "", "不入库", "直发标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "biddingReportFlag", "（不入库）", "", "不入库", "竞价报告标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "factoryDeliveryFlag", "（不入库）", "", "不入库", "厂直标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "outStockAddress", "（不入库）", "", "不入库", "出库地址无基线字段承接"),
    ("jd_orders_raw.jsonl", "overDeadline", "（不入库）", "", "不入库", "超期标记无基线字段承接"),
    ("jd_orders_raw.jsonl", "deadlineTime", "（不入库）", "", "待映射", "截止时间无基线字段承接"),
    ("jd_orders_raw.jsonl", "createTime", "（不入库）", "", "不入库", "记录创建时间，入库时间以 updated_at 为准"),
    ("jd_orders_raw.jsonl", "updateTime", "（不入库）", "", "不入库", "记录更新时间，入库时间以 updated_at 为准"),
    ("jd_orders_raw.jsonl", "updateTimeStart", "（不入库）", "", "不入库", "查询条件残留字段"),
    ("jd_orders_raw.jsonl", "updateTimeEnd", "（不入库）", "", "不入库", "查询条件残留字段"),
    ("jd_orders_raw.jsonl", "showUnderLineTml", "（不入库）", "", "不入库", "前端展示标记"),
    ("jd_orders_raw.jsonl", "（无来源）", "fact_order", "promise_days/tax_amt/cancel_reason/ar_due_date/ar_paid_date/opp_id/project_no", "待映射", "本轮无源，留空"),

    # ---------- JD 明细 jdPtradeOrderItems[] ----------
    ("jd_orders_raw.jsonl", "jdPtradeOrderItems", "fact_order_line", "（明细行集合）", "已映射", "内嵌商品行数组，全部展开为订单行"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "skuId", "dim_sku", "sku_code_jd / sku_id", "已映射", "SKU-JD-<skuId>；跨渠道编码不同不并码"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "skuName", "dim_sku", "sku_name", "已映射", "商品名原文"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "jdPrice", "fact_order_line", "unit_price", "已映射", "行单价；line_amt=round(qty×unit_price,2)"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "num", "fact_order_line", "qty", "已映射", "购买数量"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "skuUnit", "fact_order_line / dim_sku", "unit", "已映射", "单位原文；本轮源数据全空，留空标待核实"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "purchasePrice", "sku_cost_snapshot.json", "purchasePrice", "待映射", "行采购成本，未授权核算毛利/供货价；落快照"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "id", "（不入库）", "", "不入库", "行内记录 id，无基线字段承接"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "platformId", "（不入库）", "", "不入库", "平台 id 冗余"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "jdOrderId", "fact_order_line", "order_id（关联）", "已映射", "通过订单主键关联，不重复落字段"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "purchaseId", "（不入库）", "", "待映射", "采购行 id 无基线字段承接"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "skuUrl", "（不入库）", "", "待映射", "商品链接无基线字段承接"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "memo", "（不入库）", "", "待映射", "行备注无基线字段承接"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "createTime", "（不入库）", "", "不入库", "行创建时间"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "updateTime", "（不入库）", "", "不入库", "行更新时间"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "lastRate", "（不入库）", "", "不入库", "单行费率扩展字段"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "totalRate", "（不入库）", "", "不入库", "累计费率扩展字段"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "siCollectionAmount", "（不入库）", "", "不入库", "行分成金额，未授权核算"),
    ("jd_orders_raw.jsonl#jdPtradeOrderItems", "selfSupplyFlag", "（不入库）", "", "不入库", "行自供标记"),

    # ---------- JW 详情 jw_details.jsonl ----------
    ("jw_details.jsonl", "order_id", "fact_order_line", "order_id（关联）", "已映射", "关联 ORD-JW-<order_id>；仅 451 条详情订单有商品行"),
    ("jw_details.jsonl#items", "targetSkuId", "dim_sku", "sku_code_jw / sku_id", "已映射", "SKU-JW-<targetSkuId>"),
    ("jw_details.jsonl#items", "name", "dim_sku", "sku_name", "已映射", "商品名原文"),
    ("jw_details.jsonl#items", "num", "fact_order_line", "qty", "已映射", "购买数量"),
    ("jw_details.jsonl#items", "unit", "fact_order_line / dim_sku", "unit", "已映射", "单位原文"),
    ("jw_details.jsonl#items", "price", "fact_order_line", "unit_price", "已映射", "行单价；line_amt=round(qty×unit_price,2)"),
    ("jw_details.jsonl#allocationInfo", "settlementPrice", "sku_cost_snapshot.json", "settlementPrice", "待映射", "扣服务费后结算价（非原始采购成本）；未授权前不算毛利、不录供货价"),
    ("jw_details.jsonl#allocationInfo", "servicePrice", "（不入库）", "", "待映射", "服务费口径，基线无对应费用字段"),
    ("jw_details.jsonl#allocationInfo", "serviceRatio", "（不入库）", "", "待映射", "服务费率口径"),
    ("jw_details.jsonl#allocationInfo", "sellerName", "（不入库）", "", "待映射", "卖家联系电话/名称，无基线字段承接"),
    ("jw_details.jsonl#items", "skuId", "（不入库）", "", "不入库", "JW 行内 skuId 为空，以 targetSkuId 为准"),
    ("jw_details.jsonl#items", "attrs", "（不入库）", "", "待映射", "商品属性，品类主数据未建"),
    ("jw_details.jsonl#items", "model", "dim_sku", "spec（预留）", "待映射", "型号规格；本轮主数据未建，spec 留空"),
    ("jw_details.jsonl#items", "propertiesName", "（不入库）", "", "待映射", "属性名扩展字段"),
    ("jw_details.jsonl#items", "entrustId", "（不入库）", "", "待映射", "委托单 id 无基线字段承接"),
    ("jw_details.jsonl#items", "entrustNo", "（不入库）", "", "待映射", "委托单号无基线字段承接"),
    ("jw_details.jsonl#consignee", "name/address/phone", "contact_raw_snapshot.json", "联系人快照", "已映射", "与订单头联系人互为印证；归并以订单头 (name,phone) 为准"),
    ("jw_details.jsonl#order", "targetOrderCode/orderPrice/...", "fact_order（关联印证）", "order_no_platform/order_amt", "已映射", "表头 orderPrice 与明细 price×num 合计 0 差异"),
    ("jw_details.jsonl#stateList", "stateList", "（不入库）", "", "待映射", "状态字典列表，未取到枚举含义"),

    # ---------- 窗口主键清单 ----------
    ("jw_90d_ids.json", "（主键数组）", "（对账用）", "", "不入库", "90 天窗口（2026-08-30~2026-11-28）主键清单，仅用于锚点复算对账"),
]


def coverage_selfcheck():
    """对照原始 JSON 字段集，提醒未在映射表中显式列出的字段。"""
    jw = json.load(open(os.path.join(RAW, "jw_orders_raw.json"), encoding="utf-8"))["rows"][0]
    jd_lines = [x for x in open(os.path.join(RAW, "jd_orders_raw.jsonl"), encoding="utf-8").read().splitlines() if x.strip()]
    jd = json.loads(jd_lines[0])
    listed = {r[1] for r in ROWS}
    missing_jw = [k for k in jw.keys() if k not in listed]
    missing_jd = [k for k in jd.keys() if k not in listed]
    print("JW 未显式覆盖字段:", missing_jw)
    print("JD 未显式覆盖字段:", missing_jd)


def main():
    os.makedirs(ROOT, exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["源文件", "源字段", "基线表", "基线字段", "映射状态", "待映射原因"])
        for r in ROWS:
            w.writerow(r)
    coverage_selfcheck()
    from collections import Counter
    c = Counter(r[4] for r in ROWS)
    print("映射状态分布:", dict(c), "总行数:", len(ROWS))


if __name__ == "__main__":
    main()
