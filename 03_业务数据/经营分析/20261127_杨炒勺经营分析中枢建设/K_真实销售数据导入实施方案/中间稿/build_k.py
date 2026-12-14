# -*- coding: utf-8 -*-
"""K 组 CSV 生成：数据源接入矩阵 + 字段映射表。UTF-8-SIG，无 pandas。"""
import csv, os

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\K_真实销售数据导入实施方案"
os.makedirs(ROOT, exist_ok=True)

# ---------- 1. 数据源接入矩阵 ----------
matrix_header = ["数据源", "数据内容", "可获字段", "频率", "接口方式",
                 "授权状态(已授权/未授权/公开可采)", "需谁批准", "责任岗位", "对应目标表", "阻塞项"]

matrix_rows = [
    ["S1 京东商家后台", "订单/库存/价格",
     "订单号、下单时间、承诺时效、签收时间、订单金额、税额、取消原因、退货标记、应/实回款日、责任销售、关联商机、项目号；订单行 SKU/数量/单位/单价/行金额/折扣率/品类/批次号；SKU 编码/品名/品牌/品类/规格/单位/包装量/供货价/限价/可售渠道/状态",
     "订单日增量+月度全量对账；库存价格日快照", "现阶段后台人工导出 Excel；授权后评估开放平台 API",
     "未授权", "00杨炒饭 批准用途范围；店铺运营负责人给权限/API 凭证；敏感价格字段单独授权可见范围",
     "04杨炒蛋(订单)；05杨炒锅(库存价格落表)；06杨炒勺(复算)",
     "fact_order; fact_order_line; dim_sku",
     "未授权前不得取数；供货价/限价越权使用按红线；渠道枚举须归一为 JD"],
    ["S2 军网 JW 后台", "订单/报价/借用报备",
     "军网订单头与订单行、报价记录(QUOTE)、借用/报备单号、SKU 军网编码、成交发货状态",
     "日增量+月度全量", "后台导出 Excel；API 能力待授权后核实",
     "未授权", "00杨炒饭；军网对接负责人开通查询权限",
     "04杨炒蛋；05杨炒锅",
     "fact_order; fact_order_line; dim_sku",
     "报价/下浮率口径不得计销售额；军网编码须与京东 SKU 双编码映射；未授权不得引用"],
    ["S3 G采通 g3-manage.tlwok.com", "订单/服务商账号",
     "JW 与 JD 合并订单清单、订单号、服务商账号、下单日期、金额口径、SKU 行",
     "日增量；可按业务员+下单日期导出", "后台导出文件；API 对接列入 P2 评估",
     "未授权", "00杨炒饭；G采通平台管理员开通查询/导出权限",
     "04杨炒蛋；05杨炒锅",
     "fact_order; fact_order_line",
     "JW/JD 两侧同单须按 order_no_platform 去重；服务商账号须先映射到具名人员；未授权不得取数"],
    ["S4 政府采购平台(公告/中标)", "商机公告/公开中标结果",
     "公告标题、采购单位、地区、品类、预算/最高限价、采购方式、发布时间、响应截止时间、来源链接、项目编号、代理机构、中标供应商、中标金额、证据等级",
     "日巡检上新；中标结果按公告周期回填", "公开网页采集(遵守频率与合规)+公告原文摘录留痕；受限站点改手工登记",
     "公开可采", "01杨炒面 日常采集无需逐单审批；批量自动采集频率与留存报 00杨炒饭 备案",
     "01杨炒面(采集定级)；02杨炒粉(历史与归并)；05杨炒锅(入库)",
     "fact_opportunity; fact_hist_purchase; dim_customer",
     "预算 BUDGET 不计销售额；0.000000 万元多为下浮率口径非零采购；链接失效须如实标 verify_status"],
    ["S5 BI 看板 OurwayBI", "业绩汇总视图(对账用)",
     "按人/渠道/周期的目标、实绩、订单数、客户数汇总视图",
     "复盘前取快照；刷新周期以平台为准", "未授权不可取；授权后看板数据集导出或只读账号",
     "未授权", "00杨炒饭；BI 管理员开通只读账号",
     "06杨炒勺(汇总对账)；05杨炒锅(明细导出落表)",
     "fact_sales_perf",
     "BI 汇总数只能对账不能替代明细复算；口径与基线不一致以基线为准并登记 ISS；未授权不得引用"],
    ["S6 本地手工台账(Excel/CSV)", "既有商机/客户/历史采购/任务/质量台账",
     "商机 17 列、客户 13 列、历史采购 11 列、跟进任务 10 列、质量台账 8 列",
     "按台账更新批次导入；当前唯一可入库来源", "文件读取(openpyxl/csv, UTF-8-SIG, 禁止 pandas)；清洗另存副本, 原始只读",
     "已可用", "无需外部授权；入库批次与回滚报 00杨炒饭 备案",
     "05杨炒锅(入库执行)；06杨炒勺(复算验收)；01/02/03 回核字段语义",
     "fact_opportunity; dim_customer; fact_hist_purchase; fact_follow_task; fact_data_quality",
     "过渡形态缺列按空值策略+ISS 登记；历史采购明细非我方成交订单；32 vs 28 差异未裁决前不取舍"],
]

with open(os.path.join(ROOT, "K_数据源接入矩阵_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(matrix_header)
    w.writerows(matrix_rows)

# ---------- 2. 字段映射表 ----------
map_header = ["映射ID", "数据源", "来源字段", "来源类型", "目标表", "目标字段",
              "转换规则", "单位/格式处理", "空值策略", "枚举映射", "校验规则ID", "负责人"]

rows = []
def add(mid, src, field, stype, table, target, rule, unit, null, enum, qc, owner):
    rows.append([mid, src, field, stype, table, target, rule, unit, null, enum, qc, owner])

# 组一 商机台账 T01 -> fact_opportunity
OPP = "T01 商机台账_广东_20261127.xlsx / sheet 商机台账"
add("M-OPP-01", OPP, "序号", "整数", "fact_opportunity", "opp_id(派生)",
    "序号不入库；入库前由 05 按 OP-YYYYMMDD-### 顺序分配主键", "—", "无序号行不得入库", "—",
    "QC-CMP-15; QC-UNI-07", "05杨炒锅")
add("M-OPP-02", OPP, "地区", "文本", "fact_opportunity", "region",
    "归一为省/直辖市+城市；中央单位标中央/北京", "文本", "缺失留空并登记 ISS", "—",
    "QC-CMP-16", "01杨炒面")
add("M-OPP-03", OPP, "采购单位", "文本", "fact_opportunity", "cust_name_raw",
    "全称原文保留；按客户归并规则匹配 cust_id，匹配不上留空", "文本", "必填；空值阻断", "—",
    "QC-CON-04; QC-UNI-08", "02杨炒粉")
add("M-OPP-04", OPP, "项目名称", "文本", "fact_opportunity", "opp_name",
    "公告标题原文，不缩写改写", "文本", "必填；空值退回补录", "—",
    "QC-CMP-16", "01杨炒面")
add("M-OPP-05", OPP, "采购品类", "文本", "fact_opportunity", "cat_id",
    "按 F 组品类树归类；未匹配入其他不匹配并登记", "—", "留空登记 ISS", "品类枚举(F 组)",
    "QC-VAL-18", "01杨炒面")
add("M-OPP-06", OPP, "预算金额", "金额文本", "fact_opportunity", "budget_amt",
    "金额归一为元；口径固定 BUDGET，不计销售额；不可解析留空，原文留备查列", "万元×10000 转元；原文留 amt_text",
    "未披露/待核实不得填 0", "amt_kind=BUDGET", "QC-VAL-02; QC-VAL-04; QC-VAL-13", "06杨炒勺")
add("M-OPP-07", OPP, "采购方式", "文本", "fact_opportunity", "purchase_method",
    "原文映射到标准采购方式枚举", "文本", "待核实保留文本",
    "公开招标/邀请招标/竞争性磋商/协议比价(框采)/框架协议征集/二次竞价/网上商城反拍/待核实",
    "QC-VAL-18", "01杨炒面")
add("M-OPP-08", OPP, "发布时间", "日期文本", "fact_opportunity", "notice_date",
    "日期归一 YYYY-MM-DD；时间不明写待核实，不编造", "YYYY-MM-DD", "日期不可解析留文本并登记", "—",
    "QC-VAL-05", "01杨炒面")
add("M-OPP-09", OPP, "截止时间", "日期文本", "fact_opportunity", "deadline",
    "日期归一；已过期且状态非过期存档/排除触发时限校验", "YYYY-MM-DD", "过期如实标注", "—",
    "QC-TIM-02; QC-VAL-05", "01杨炒面")
add("M-OPP-10", OPP, "响应期状态", "文本", "fact_opportunity", "opp_status",
    "映射到商机状态五值", "文本", "空值退回补录",
    "有效-优先跟进/有效-跟踪核实/有效-潜在观察/排除/过期存档", "QC-VAL-09", "01杨炒面")
add("M-OPP-11", OPP, "商机等级", "文本", "fact_opportunity", "opp_grade",
    "A/B/C/D/E；D=排除，E=过期存档", "文本", "默认待核实", "A/B/C/D/E",
    "QC-VAL-08", "01杨炒面")
add("M-OPP-12", OPP, "匹配度", "文本", "fact_opportunity", "next_action(素材)",
    "匹配度描述作为下一步行动与证据备注素材，不据此自造评分", "文本", "留空", "—",
    "QC-CMP-16", "03杨炒饼")
add("M-OPP-13", OPP, "采购需求与评级依据", "长文本", "fact_opportunity", "证据备注",
    "原文保留三态标记；推测不得写成事实", "文本", "留空", "证据等级 A/B/待核实",
    "QC-VAL-12", "02杨炒粉")
add("M-OPP-14", OPP, "风险／待核实", "文本", "fact_opportunity", "risk_desc",
    "风险原文保留；无明显风险写待评估", "文本", "待评估", "—", "—", "01杨炒面")
add("M-OPP-15", OPP, "来源链接", "URL", "fact_opportunity", "source_url",
    "非空须 http/https 开头；无链接写未披露(列表摘要)，不得编造", "URL 文本", "未披露按规定文本", "—",
    "QC-VAL-17", "01杨炒面")
add("M-OPP-16", OPP, "下一步动作", "文本", "fact_opportunity", "next_action",
    "依据上游建议动作摘录；无则待研究/待核实", "文本", "不得填 0 或空泛承诺", "—",
    "QC-CMP-19", "03杨炒饼")
add("M-OPP-17", OPP, "下一步动作期限", "日期文本", "fact_opportunity", "action_deadline",
    "随下一步动作提取截止日期；无则待核实", "YYYY-MM-DD", "待核实留文本", "—",
    "QC-TIM-01", "03杨炒饼")
add("M-OPP-18", OPP, "检索时间", "日期时间", "fact_opportunity", "updated_at",
    "归一为入库/更新时间戳", "YYYY-MM-DD HH:MM:SS", "取基准日 2026-11-27", "—",
    "QC-TIM-03", "05杨炒锅")
add("M-OPP-19", OPP, "(派生)客户归并", "外键", "fact_opportunity", "cust_id",
    "按单位全称匹配 dim_customer；匹配不到留空并登记关联悬空", "—", "可空；挂 QC-CON-04", "—",
    "QC-CON-04", "02杨炒粉")
add("M-OPP-20", OPP, "(派生)来源渠道", "文本", "fact_opportunity", "source_channel",
    "由来源链接/平台判定渠道枚举", "—", "留痕放行", "JW/JD/GOV/ENT/DIRECT",
    "QC-CMP-17", "01杨炒面")
add("M-OPP-21", OPP, "(派生)证据等级", "文本", "fact_opportunity", "evidence_level",
    "取 T02 核验表与公告原文判定", "—", "待核实", "A/B/待核实", "QC-VAL-12", "01杨炒面")
add("M-OPP-22", OPP, "(派生)漏斗阶段", "文本", "fact_opportunity", "stage",
    "按 D 组阶段初始化映射落八阶段", "—", "未记录阶段不得假设完成",
    "线索/有效商机/客户接触/需求确认/报价/成交/交付/复购", "QC-VAL-18", "03杨炒饼")
add("M-OPP-23", OPP, "(派生)口径标签", "枚举", "fact_opportunity", "amt_kind",
    "商机预算统一打 BUDGET", "—", "必填", "BUDGET", "QC-VAL-02", "06杨炒勺")
add("M-OPP-24", OPP, "项目编号/代理机构(T01 缺列)", "文本", "fact_opportunity", "project_no; agency_name",
    "T01 无此两列，留空登记；中标公告补充后回填", "文本", "留空登记 ISS", "—", "QC-CON-12", "01杨炒面")

# 组二 客户档案 -> dim_customer
CUS = "客户档案.csv / 主台账 sheet 客户主档案"
add("M-CUS-01", CUS, "客户编号", "文本", "dim_customer", "cust_id",
    "CUST-### 沿用，主键唯一", "—", "必填；空值阻断", "CUST-###", "QC-CMP-01; QC-UNI-01", "05杨炒锅")
add("M-CUS-02", CUS, "客户单位名称", "文本", "dim_customer", "cust_name",
    "全称去括号备注后存 cust_name；重复全称触发归并校验", "文本", "必填；空值阻断", "—",
    "QC-CMP-02; QC-UNI-02", "02杨炒粉")
add("M-CUS-03", CUS, "客户单位名称(括号简称)", "文本", "dim_customer", "cust_short_name",
    "括号内简称/旧称入简称字段，归并说明留档", "文本", "可空", "—", "QC-UNI-02", "02杨炒粉")
add("M-CUS-04", CUS, "单位类型", "文本", "dim_customer", "cust_type",
    "映射到客户类型枚举", "文本", "留空登记", "国务院组成部门/公安派出机构/事业单位/国有企业/其他",
    "QC-VAL-18", "02杨炒粉")
add("M-CUS-05", CUS, "所属地区", "文本", "dim_customer", "province",
    "拆分省/直辖市", "文本", "留空", "—", "—", "02杨炒粉")
add("M-CUS-06", CUS, "所属地区", "文本", "dim_customer", "city",
    "拆分城市；中央单位标北京", "文本", "留空", "—", "—", "02杨炒粉")
add("M-CUS-07", CUS, "主要采购品类", "文本", "dim_customer", "tier_tags",
    "主营品类入标签/摘要；明细关联 SKU 与历史表", "文本", "可空",
    "年度集中采购型/比价型/单一品类/多品类/新进入", "QC-VAL-18", "02杨炒粉")
add("M-CUS-08", CUS, "历史公开采购记录", "长文本", "dim_customer", "证据备注(关联 fact_hist_purchase)",
    "摘要留档；逐条明细入 fact_hist_purchase，主表只存引用，不汇总金额", "文本", "可空", "—",
    "QC-VAL-16", "02杨炒粉")
add("M-CUS-09", CUS, "采购频率特征", "文本", "dim_customer", "avg_interval_days(素材)",
    "频次描述原文保留；可解析间隔天数再入数值，否则留空", "天数(可解析时)", "样本不足留空", "—",
    "QC-VAL-07", "02杨炒粉")
add("M-CUS-10", CUS, "客户价值等级", "文本", "dim_customer", "cust_tier",
    "上游定级仅参考；A/B/C/D 以 KPI-CUST-07/08/09/10/11 与基线第五节由 06 复算覆盖", "—", "复算前留空",
    "A/B/C/D", "QC-VAL-07", "06杨炒勺")
add("M-CUS-11", CUS, "价值评级依据", "长文本", "dim_customer", "证据备注",
    "保留三态标记；推测不得写成事实", "文本", "可空", "证据等级 A/B/待核实", "QC-VAL-12", "02杨炒粉")
add("M-CUS-12", CUS, "当前关联商机", "文本", "dim_customer", "关联 fact_opportunity.opp_id",
    "多商机并列拆分；关联悬空触发外键校验", "—", "可空但须说明", "—", "QC-CON-04", "02杨炒粉")
add("M-CUS-13", CUS, "客户研究成果路径", "路径", "dim_customer", "证据路径字段",
    "绝对路径留档，不落业务数值字段", "文本路径", "可空", "—", "QC-CON-12", "02杨炒粉")
add("M-CUS-14", CUS, "覆盖能力待核实项", "长文本", "dim_customer", "risk_desc(备注)",
    "逐条列示；未核实不转成结论", "文本", "可空", "—", "—", "02杨炒粉")
add("M-CUS-15", CUS, "最后更新时间", "日期", "dim_customer", "updated_at",
    "时间戳归一", "YYYY-MM-DD HH:MM:SS", "取基准日", "—", "QC-TIM-03", "05杨炒锅")
add("M-CUS-16", CUS, "(派生)归并标记", "枚举", "dim_customer", "merge_flag",
    "默认 N；母子/本部与直属单位合并须 00 拍板后改 Y 并留归并说明", "—", "默认 N", "Y/N",
    "QC-VAL-06", "00杨炒饭")
add("M-CUS-17", CUS, "(派生)客户状态", "枚举", "dim_customer", "cust_status",
    "默认有效；合并/作废按裁决", "—", "默认有效", "有效/合并/作废", "QC-CMP-03; QC-VAL-06", "05杨炒锅")
add("M-CUS-18", CUS, "(派生)责任销售", "外键", "dim_customer", "owner_sales_id",
    "未派单留空，不写含糊指代", "—", "留空", "00–06 具名枚举", "QC-VAL-12", "00杨炒饭")
add("M-CUS-19", CUS, "(派生)成交日期", "日期", "dim_customer", "first_deal_date; last_deal_date",
    "历史公开记录不等于我方成交；订单未接入前留空，不得用公告日期顶替", "YYYY-MM-DD", "留空", "—",
    "QC-CON-14", "06杨炒勺")

# 组三 历史采购明细 -> fact_hist_purchase
HIS = "历史采购明细表.csv"
add("M-HIS-01", HIS, "客户编号", "外键", "fact_hist_purchase", "cust_id",
    "外键校验；匹配不到退回 02杨炒粉", "—", "必填", "CUST-###", "QC-CMP-23; QC-CON-07", "02杨炒粉")
add("M-HIS-02", HIS, "采购时间", "日期文本", "fact_hist_purchase", "purchase_time_text",
    "招标/中标两段日期原文保留，不强制归一", "原文文本", "不可解析留原文", "—", "QC-VAL-05", "05杨炒锅")
add("M-HIS-03", HIS, "采购品类", "文本", "fact_hist_purchase", "purchase_cat",
    "历史公开品类原文归类", "文本", "可空", "—", "QC-CMP-23", "02杨炒粉")
add("M-HIS-04", HIS, "公开项目名称", "文本", "fact_hist_purchase", "project_name",
    "项目全称原文；业务键组成部分", "文本", "必填", "—", "QC-CMP-23; QC-UNI-12", "05杨炒锅")
add("M-HIS-05", HIS, "金额口径(预算/成交/框架单价/下浮率分列)", "枚举", "fact_hist_purchase", "amt_kind_tag",
    "映射四类口径；同行多口径顿号分列；本表不出现 CONTRACT/QUOTE", "—", "必填",
    "BUDGET/DEAL/FRAME_UNIT/DISCOUNT", "QC-VAL-02; QC-VAL-16", "06杨炒勺")
add("M-HIS-06", HIS, "金额数值与单位", "金额文本", "fact_hist_purchase", "amt_text",
    "公告原文金额文本原样留存", "原文文本", "未披露留原文", "—", "QC-VAL-13", "05杨炒锅")
add("M-HIS-07", HIS, "金额数值与单位(可解析)", "数值", "fact_hist_purchase", "amt_value",
    "万元×10000 转元；括号元值优先；偏差>1% 进隔离区", "统一元", "不可解析记空", "—",
    "QC-VAL-04; QC-VAL-13", "06杨炒勺")
add("M-HIS-08", HIS, "金额数值与单位(原始单位)", "文本", "fact_hist_purchase", "amt_unit",
    "归一后留原始单位备查", "元/万元", "可空", "元/万元", "QC-VAL-13", "05杨炒锅")
add("M-HIS-09", HIS, "中标/成交供应商", "文本", "fact_hist_purchase", "supplier_name",
    "中标方原文；未披露记未披露", "文本", "未披露", "—", "QC-VAL-12", "02杨炒粉")
add("M-HIS-10", HIS, "来源链接", "URL", "fact_hist_purchase", "source_url",
    "多链接分号分隔；URL 格式校验", "URL 文本", "未披露按规定文本", "—", "QC-VAL-17", "01杨炒面")
add("M-HIS-11", HIS, "证据等级", "文本", "fact_hist_purchase", "evidence_level",
    "A/B/待核实", "—", "待核实", "A/B/待核实", "QC-VAL-12", "02杨炒粉")
add("M-HIS-12", HIS, "归属主体", "文本", "fact_hist_purchase", "belong_entity",
    "本部/分局/直属单位等归并主体说明", "文本", "可空", "—", "QC-CMP-23", "02杨炒粉")
add("M-HIS-13", HIS, "备注(在招互引/缺失说明)", "长文本", "fact_hist_purchase", "remark",
    "原文保留口径提示", "文本", "可空", "—", "QC-CMP-23", "05杨炒锅")
add("M-HIS-14", HIS, "(派生)历史记录编号", "文本", "fact_hist_purchase", "hist_id",
    "HIST-### 由 05 顺序分配，主键唯一", "—", "必填", "HIST-###", "QC-CMP-22; QC-UNI-12", "05杨炒锅")
add("M-HIS-15", HIS, "(派生)更新时间", "日期时间", "fact_hist_purchase", "updated_at",
    "入库/更新时间戳", "YYYY-MM-DD HH:MM:SS", "取基准日", "—", "QC-TIM-03", "05杨炒锅")

# 组四 跟进任务 -> fact_follow_task
TASK = "跟进任务台账.csv"
add("M-TASK-01", TASK, "任务编号", "文本", "fact_follow_task", "task_id",
    "TASK-### 沿用，主键唯一", "—", "必填；空值阻断", "TASK-###", "QC-CMP-18; QC-UNI-09", "05杨炒锅")
add("M-TASK-02", TASK, "关联商机编号", "外键", "fact_follow_task", "opp_id",
    "多编号拆分逐个外键校验；可留空但须在任务内容说明", "—", "可空", "OP-###", "QC-CON-05", "03杨炒饼")
add("M-TASK-03", TASK, "关联客户编号", "外键", "fact_follow_task", "cust_id",
    "多编号拆分校验", "—", "可空", "CUST-###", "QC-CON-06", "03杨炒饼")
add("M-TASK-04", TASK, "任务内容", "长文本", "fact_follow_task", "task_content",
    "原文；空值阻断", "文本", "必填", "—", "QC-CMP-19", "03杨炒饼")
add("M-TASK-05", TASK, "任务责任岗位", "枚举", "fact_follow_task", "owner_role",
    "映射军团具名编制，不得写销售部/业务员", "文本", "必填", "00杨炒饭/01杨炒面/02杨炒粉/03杨炒饼/04杨炒蛋/05杨炒锅/06杨炒勺",
    "QC-VAL-12", "03杨炒饼")
add("M-TASK-06", TASK, "任务优先级", "枚举", "fact_follow_task", "task_priority",
    "归一到优先级枚举", "—", "可空", "高/中/低 或 P1/P2/P3", "QC-VAL-18", "03杨炒饼")
add("M-TASK-07", TASK, "截止日期", "日期", "fact_follow_task", "due_date",
    "日期归一；逾期且状态未关闭触发时限校验", "YYYY-MM-DD HH:MM", "待核实留文本", "—",
    "QC-TIM-01; QC-VAL-05", "03杨炒饼")
add("M-TASK-08", TASK, "执行状态", "枚举", "fact_follow_task", "exec_status",
    "状态枚举归一", "—", "必填", "未开始/进行中/已完成/已搁置/已取消", "QC-VAL-10", "05杨炒锅")
add("M-TASK-09", TASK, "任务成果", "长文本", "fact_follow_task", "task_result",
    "已完成时必填", "文本", "未完成留空", "—", "QC-CON-10", "03杨炒饼")
add("M-TASK-10", TASK, "未完成原因", "长文本", "fact_follow_task", "fail_reason",
    "非已完成/已取消/已搁置时必填", "文本", "条件必填", "—", "QC-CON-10", "03杨炒饼")
add("M-TASK-11", TASK, "(派生)创建时间", "日期时间", "fact_follow_task", "created_at",
    "取台账建档日，缺省用基准日 2026-11-27", "YYYY-MM-DD HH:MM:SS", "缺省基准日", "—", "QC-CON-14", "05杨炒锅")
add("M-TASK-12", TASK, "(派生)关闭时间", "日期时间", "fact_follow_task", "closed_at",
    "已完成填完成日；其余留空", "YYYY-MM-DD", "未完成留空", "—", "QC-CON-14", "05杨炒锅")

# 组五 质量台账 -> fact_data_quality
DQ = "主台账 sheet 数据质量与风险台账"
add("M-DQ-01", DQ, "数据问题编号", "文本", "fact_data_quality", "issue_id",
    "ISS-### 沿用，主键唯一", "—", "必填；空值阻断", "ISS-###", "QC-CMP-21; QC-UNI-11", "05杨炒锅")
add("M-DQ-02", DQ, "对象", "文本", "fact_data_quality", "table_name; object_id",
    "对象编号回溯到所属表；回溯不到标待核实", "文本", "必填", "—", "QC-CON-12", "05杨炒锅")
add("M-DQ-03", DQ, "问题类型", "枚举", "fact_data_quality", "issue_type",
    "映射问题类型枚举；口径混用关联 KPI-ALERT-08", "—", "必填",
    "缺失字段/真实性风险/重复风险/关联悬空/截止时间异常/口径混用", "QC-VAL-18", "06杨炒勺")
add("M-DQ-04", DQ, "缺失字段", "文本", "fact_data_quality", "field_name",
    "定位具体字段；多字段分列", "文本", "可空", "—", "QC-CMP-21", "05杨炒锅")
add("M-DQ-05", DQ, "真实性风险", "长文本", "fact_data_quality", "sample_desc",
    "风险描述与样例入样例描述", "文本", "可空", "—", "QC-CON-12", "06杨炒勺")
add("M-DQ-06", DQ, "重复风险", "长文本", "fact_data_quality", "sample_desc",
    "重复线索与样例入样例描述", "文本", "可空", "—", "QC-UNI-11", "05杨炒锅")
add("M-DQ-07", DQ, "处理建议", "文本", "fact_data_quality", "action_desc",
    "原文转修正建议", "文本", "可空", "—", "—", "06杨炒勺")
add("M-DQ-08", DQ, "处理状态", "枚举", "fact_data_quality", "issue_status",
    "状态枚举归一", "—", "必填", "待处理/处理中/已闭环/保留观察", "QC-VAL-10", "05杨炒锅")
add("M-DQ-09", DQ, "(派生)规则编号", "文本", "fact_data_quality", "rule_id",
    "挂钩 H 组 QC- 编号，能挂钩则填", "—", "可空", "QC-<域>-NN", "QC-UNI-11", "06杨炒勺")
add("M-DQ-10", DQ, "(派生)严重级别", "枚举", "fact_data_quality", "severity",
    "按 QC 规则级别映射", "—", "可空", "致命/严重/一般/提示", "QC-VAL-18", "06杨炒勺")
add("M-DQ-11", DQ, "(派生)异常计数", "数值", "fact_data_quality", "error_count",
    "可统计则填，否则留空", "条数(非负)", "可空", "—", "QC-VAL-04", "05杨炒锅")
add("M-DQ-12", DQ, "(派生)发现时间", "日期时间", "fact_data_quality", "detected_at",
    "取登记日，缺省基准日", "YYYY-MM-DD HH:MM:SS", "缺省基准日", "—", "QC-CON-14", "05杨炒锅")
add("M-DQ-13", DQ, "(派生)闭环时间", "日期时间", "fact_data_quality", "closed_at",
    "已闭环填闭环日；其余留空", "YYYY-MM-DD", "未闭环留空", "—", "QC-CON-14", "05杨炒锅")

with open(os.path.join(ROOT, "K_字段映射表_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(map_header)
    w.writerows(rows)

print("matrix rows:", len(matrix_rows))
print("mapping rows:", len(rows))
