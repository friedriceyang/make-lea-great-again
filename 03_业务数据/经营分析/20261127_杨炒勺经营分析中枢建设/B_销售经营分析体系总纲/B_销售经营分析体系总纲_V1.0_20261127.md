# B 销售经营分析体系总纲（V1.0，基准日 2026-11-27）

> 责任岗位：06杨炒勺·销售复盘专员（主笔）；体系裁决：00杨炒饭·销售作战指挥官；落表执行：05杨炒锅·数据台账专员。
> 口径来源：00_口径规范\00_口径基线_作业规范_20261127.md（冻结版，唯一真源）；指标定义与公式见 `A_经营指标字典\A_炒炒军团经营指标字典_V1.0_20261127.md`。
> 技能底层：06 岗位技能包 `references\analysis-modules.md`（十模块）、`references\output-standard.md`（十段式），阈值与模块口径不推翻、只细化。
> 本轮性质：建体系、建结构、建规则、建模板；**不产出经营结论，不编造销售数据**。真实销售订单 0 条，京东后台/军网/G采通/BI 均未授权取数。

---

## 一、体系地图（数据层 → 指标层 → 分析层 → 决策层）

体系分四层，自上而下取数、自下而上支撑决策；每层的输入、产出、责任岗位与落表载体固定如下。

### 1.1 四层职责图（并入本总纲，不单独建文件）

| 层级 | 定位 | 输入 | 产出 | 责任岗位 | 落表/载体（基线第九节物理表） |
|---|---|---|---|---|---|
| ① 数据层 | 原始记录采集、清洗、编号、入库与质量管控 | 商机台账、客户档案、跟进任务、历史采购明细；后续接入京东/军网/G采通/BI 订单与业绩 | 9 张物理表 + 1 张历史支持表的干净明细记录；编号（CUST-/OP-/TASK-/ISS-/ORD-）；三态与证据标记；数据质量台账 | 05杨炒锅（主）；01杨炒面 供商机；02杨炒粉 供客户；04杨炒蛋 供订单履约 | dim_customer／fact_order／fact_order_line／dim_sku／fact_sales_perf／fact_opportunity／fact_follow_task／fact_alert／fact_data_quality；支持表 fact_hist_purchase（TBL-HIST，历史公开采购记录） |
| ② 指标层 | 按字典把明细加工为 78 项可复算 KPI | 数据层 9 张表；A 字典公式、口径、阈值 | 78 项指标按期快照；指标异常标记；指标口径版本记录 | 06杨炒勺（主算）；05杨炒锅 供数与字段 | A 字典（MD/CSV/XLSX）；fact_sales_perf 按期汇总；fact_alert 指标触发记录 |
| ③ 分析层 | 按十模块把指标组合为经营诊断与复盘结论 | 指标层 KPI 序列；既有台账；十模块口径 | 模块分析结论（事实/推断/待核实/预测四档标注）；十段式复盘报告；行动任务卡；增长机会清单 | 06杨炒勺（主分析）；02杨炒粉 客户；03杨炒饼 策略与机会；04杨炒蛋 履约风险 | J_销售经营复盘模板；fact_follow_task 行动任务；GO- 机会清单 |
| ④ 决策层 | 把诊断结论转为指挥动作、派单与授权边界 | 分析层结论、任务卡、机会清单、预警清单 | 派单、优先级、报价/账期/对外动作授权；资源调配；下一轮数据补入要求 | 00杨炒饭（指挥）；01–05 执行落地 | 指挥决策记录；预警处置闭环；T-YYYYMMDD-NN 复盘任务 |

### 1.2 层间勾稽规则

- 数据层未入库的记录，指标层不得用替代指标或行业均值补齐；字段缺失时指标写「无法计算」+ 缺哪个字段。
- 指标层任何数字必须能回溯到数据层某张表、某个字段、某行筛选条件；分析层引用指标只写 KPI 编号 + 中文名。
- 决策层不得越过分析层直接引用未授权数据源的数字；对外动作（联系客户、报价、发邮件）须 00杨炒饭 授权后由对应岗位执行。

---

## 二、七域指标如何支撑十模块

十模块编号沿用 `analysis-modules.md`；下列映射与 `B_指标到模块映射_20261127.csv` 78 行逐条对应。模块取数时只引用 KPI 编号，公式回 A 字典。

### 模块1 销售业绩分析
- 核心 KPI：KPI-PERF-01 销售额、KPI-PERF-02 订单数、KPI-PERF-03 成交客户数、KPI-PERF-04 客单价、KPI-PERF-05 订单均价、KPI-PERF-06 目标完成率、KPI-PERF-07 目标缺口额、KPI-PERF-08 业绩同比、KPI-PERF-09 业绩环比、KPI-PERF-10 预计达成额、KPI-PERF-12 单月波动偏离度。
- 配套：KPI-ORD-06 订单金额中位数（防大单拉偏）、KPI-ORD-10 大单占比。
- 成因归类固定四类：客户结构／商品结构／渠道／执行（跟进与转化）。

### 模块2 客户价值分析
- 核心 KPI：KPI-CUST-01 存量客户数、KPI-CUST-03 客户贡献占比、KPI-CUST-04 客户集中度 CR3、KPI-CUST-05 客均品类数、KPI-CUST-06 平均采购间隔、KPI-CUST-07 M 金额分、KPI-CUST-08 F 频次分、KPI-CUST-09 R 活跃分、KPI-CUST-10 客户价值总分、KPI-CUST-11 客户分层、KPI-CUST-12 客户价值迁移。
- 配套：KPI-PERF-03 成交客户数、KPI-SKU-08 客均 SKU 数。
- 硬约束：禁用单一金额定级；三维 0–3 分、分层 A/B/C/D 判定表逐字沿用基线第五节。

### 模块3 客户增长与流失分析
- 核心 KPI：KPI-GROW-01 复购客户数、KPI-GROW-02 复购率、KPI-GROW-03 客户留存率、KPI-GROW-04 沉睡客户数、KPI-GROW-05 流失客户数、KPI-GROW-06 流失率、KPI-GROW-07 金额缩减率、KPI-GROW-08 采购间隔倍数、KPI-GROW-09 品类拓展率、KPI-GROW-10 客户净增长。
- 配套：KPI-CUST-02 新增客户数、KPI-CUST-06 平均采购间隔、KPI-SKU-11 复购 SKU 数。
- 状态判定：新增／复购／沉睡／流失／缩减／品类缩减／间隔拉长／异常，阈值沿用模块3 表。

### 模块4 商品与品类分析
- 核心 KPI：KPI-SKU-01 SKU 销售额、KPI-SKU-02 SKU 销量、KPI-SKU-03 SKU 金额占比、KPI-SKU-04 品类金额占比、KPI-SKU-05 SKU 客户覆盖率、KPI-SKU-06 单 SKU 品类内集中度、KPI-SKU-07 关联共现次数、KPI-SKU-08 客均 SKU 数、KPI-SKU-09 在售品类数、KPI-SKU-10 SKU 四象限归类、KPI-SKU-11 复购 SKU 数。
- 配套：KPI-ORD-07 单订单 SKU 行数、KPI-GROW-07 金额缩减率、KPI-GROW-09 品类拓展率。
- 硬约束：无成本数据只谈销售额与结构，禁止推算毛利；四象限以销量、金额增速中位数为界。

### 模块5 渠道与平台分析
- 核心 KPI：KPI-ORD-08 渠道结构占比。
- 配套：KPI-PERF-02 订单数、KPI-PERF-04 客单价、KPI-PERF-05 订单均价、KPI-ORD-01 履约完成率、KPI-ORD-02 订单取消率、KPI-ORD-03 退货退款率、KPI-ORD-04 平均交付周期、KPI-ORD-05 逾期交付率、KPI-ORD-09 账期逾期率、KPI-SKU-04 品类金额占比。
- 渠道枚举 JW／JD／GOV／ENT／DIRECT；单渠道占比 >70% 触发橙色；未授权渠道写「无授权数据，未纳入对比」，不估算。

### 模块6 销售人员分析
- 核心 KPI：KPI-PERF-11 人均产出、KPI-GROW-12 销售开发评价分。
- 配套：KPI-PERF-06 目标完成率、KPI-PERF-03 成交客户数、KPI-CUST-02 新增客户数、KPI-GROW-02 复购率、KPI-FUNNEL-05 整体商机转化率、KPI-FUNNEL-10 商机按期动作率、KPI-ALERT-09 跟进任务逾期率。
- 评价规则：只做结构描述（靠大单/靠客户数/靠复购/靠新开），业绩结果不归因个人能力；客户覆盖与业绩背离标黄，查商机质量与转化。

### 模块7 销售漏斗分析
- 核心 KPI：KPI-FUNNEL-01 线索数、KPI-FUNNEL-02 有效商机数、KPI-FUNNEL-03 阶段存量、KPI-FUNNEL-04 阶段转化率、KPI-FUNNEL-05 整体商机转化率、KPI-FUNNEL-06 阶段停滞天数、KPI-FUNNEL-07 停滞商机预算额、KPI-FUNNEL-08 成交周期中位数、KPI-FUNNEL-09 预计成交价值、KPI-FUNNEL-10 商机按期动作率、KPI-FUNNEL-11 投标中标率。
- 固定八阶段：线索→有效商机→客户接触→需求确认→报价→成交→交付→复购；未记录阶段不得假设已完成。

### 模块8 销售异常预警
- 核心 KPI：KPI-ALERT-01 预警条数、KPI-ALERT-02 红色预警 24h 定责率、KPI-ALERT-03 预警时限内响应率、KPI-ALERT-04 预警闭环率、KPI-ALERT-05 平均处置时长、KPI-ALERT-06 关键字段缺失率、KPI-ALERT-07 数据异常记录率、KPI-ALERT-08 口径冲突未闭环数、KPI-ALERT-09 跟进任务逾期率、KPI-ALERT-10 异常波动指标数。
- 配套触发源：KPI-PERF-12 单月波动偏离度、KPI-ORD-08 渠道结构占比、KPI-SKU-06 单 SKU 品类内集中度、KPI-GROW-04 沉睡客户数、KPI-GROW-05 流失客户数、KPI-GROW-08 采购间隔倍数、KPI-FUNNEL-06 阶段停滞天数。
- 四级阈值沿用基线第六节；每条预警必带编号、级别、触发数据、影响估计、责任岗位、建议动作、复核日期。

### 模块9 销售增长机会
- 核心 KPI：KPI-GROW-11 增长机会潜在价值。
- 配套：KPI-GROW-09 品类拓展率、KPI-SKU-07 关联共现次数、KPI-FUNNEL-09 预计成交价值、KPI-SKU-05 SKU 客户覆盖率。
- 机会来源六类：老客户增购／老客户复购／品类扩展／新客户开发／商机转化／交叉销售；潜在价值仅允许历史同类均值、历史额×保守比例（默认 15%，须标假设）两法。

### 模块10 销售预测
- 核心 KPI：KPI-PERF-10 预计达成额、KPI-FUNNEL-09 预计成交价值。
- 配套：KPI-PERF-08 业绩同比、KPI-PERF-09 业绩环比、KPI-PERF-12 单月波动偏离度。
- 前提：≥12 个月连续数据、无大额一次性项目污染；预测与实绩分表，置信度低于中的预测不进考核口径。

---

## 三、指标治理规则

### 3.1 唯一真源
- A 字典（MD/CSV/XLSX）是 78 项指标编号、中文名、英文代码、公式、口径要点的唯一真源；基线第八节冻结期间不得另立口径。
- 其他交付物引用指标只写「KPI-XXX-NN 中文名」；公式、阈值、枚举回指 A 字典与基线对应章节，不得复制改写。

### 3.2 版本管理
- 字典版本号 `V<主>.<次>`，基准日写入文件名；XLSX「版本与变更记录」sheet 留痕：版本、日期、变更类型、变更内容、提出/批准岗位、生效说明。
- 基线冻结轮次内，字典公式与编号不随单份报告改动；报告层的口径解释不得回流改字典。

### 3.3 变更流程
1. **新增指标**：提出岗位登记拟增项（建议编号 `KPI-<域>-NN`、英文名、公式、口径、阈值、来源字段、理由）→ 06杨炒勺 审核口径冲突 → 00杨炒饭 批准 → 06杨炒勺 补号入库 → 05杨炒锅 落表。
2. **修改指标**：06杨炒勺 起草变更说明（原口径/新口径/影响指标/兼容处理）→ 00杨炒饭 批准 → 更新字典三格式与变更记录。
3. **废弃指标**：先标记 `废弃`、保留编号与历史版本，观察一个复盘周期无引用后由 05杨炒锅 归档；不得直接删行。

### 3.4 冲突裁决
- 两表/两岗位数字冲突：不取舍、不取平均，按 `ISS-` 编号登记 fact_data_quality（问题类型='口径混用'），关联 KPI 编号、双方数值、差异、缺口材料与责任岗位。
- 裁决权归 00杨炒饭；06杨炒勺 提供复算证据与口径建议；闭环须留裁决人、口径、生效时间。冲突未闭环前，相关指标标灰色、不下结论。

### 3.5 废弃指标处理
- 废弃指标从「当期监控清单」移出，但保留历史快照可追溯；被废弃指标若仍被旧报告引用，在报告中标注「该指标已废弃，口径见变更记录」。

---

## 四、与既有台账/岗位的接口

### 4.1 岗位 → 填什么表 → 什么字段

| 岗位 | 上游/本岗产出 | 落表（物理表） | 主要字段 | 既有过渡台账（只读，路径见基线第二节） |
|---|---|---|---|---|
| 01杨炒面 | 商机搜集、评级、阶段推进 | fact_opportunity | opp_id, opp_name, cust_id, region, source_channel, source_url, notice_date, deadline, budget_amt, cat_id, opp_grade, opp_status, stage, stage_enter_date, last_advance_date, next_action, action_deadline, verify_status, evidence_level | `商机台账_广东_20261127.xlsx`；`商机核验表_广东T02_20261127.xlsx`；主台账 sheet「商机主台账」28 行×26 列 |
| 02杨炒粉 | 客户档案、分层与标签；历史公开采购记录整理与客户画像 | dim_customer；fact_hist_purchase（TBL-HIST） | cust_id, cust_name, parent_cust_id, merge_flag, owner_sales_id, first_deal_date, last_deal_date, avg_interval_days, cat_cnt, m_score, f_score, r_score, cfr_score, cust_tier, tier_tags, cust_status, credit_days；hist_id, cust_id, 采购时间/品类/项目名称/金额口径/金额数值与单位/中标供应商/来源链接/证据等级/归属主体/备注（承接历史采购明细表 11 列） | `客户档案.csv`（2 行×13 列，CUST-001/CUST-002）；主台账 sheet「客户主档案」2 行；`历史采购明细表.csv` 27 条 |
| 03杨炒饼 | 策略动作、机会清单、投标跟踪 | fact_follow_task；GO- 机会清单 | task_id, opp_id, cust_id, task_content, owner_role, task_priority, due_date, exec_status, task_result；机会字段见模块9 八项 | 主台账 sheet「跟进任务台账」12 行×10 列；`跟进任务台账.csv`（已完成 1／未开始 11） |
| 04杨炒蛋 | 订单履约、供货核验、回款状态 | fact_order；fact_order_line | order_id, platform_channel, cust_id, order_date, promise_days, sign_date, order_amt, amt_kind, deliver_status, cancel_reason, return_flag, ar_due_date, ar_paid_date, sales_id, opp_id；line_id, sku_id, qty, unit, unit_price, line_amt, cat_id | 当前无我方成交订单（0 条）；历史公开记录见 `历史采购明细表.csv` 27 条（不等同成交订单） |
| 05杨炒锅 | 建台账、字段规则、入库、质量管控；历史支持表落库与分层 | 全部 9 张表；fact_hist_purchase（TBL-HIST）；fact_data_quality | 主键/业务唯一键/updated_at/data_source/evidence_level；hist_id 主键、cust_id 外键；issue_id, table_name, field_name, issue_type, severity, error_count, issue_status | `F_数据字段说明及编号规则.md`；主台账 sheet「数据质量与风险台账」18 行×8 列；`台账汇总_20261127.xlsx`；`历史采购明细表.csv` 27 条 |
| 06杨炒勺 | 指标复算、模块分析、预警与复盘 | fact_sales_perf；fact_alert；指标字典 | perf_id, period_type, period_start, period_end, sales_id, target_amt, actual_amt, tgt_ach_rate, gap_amt；alert_id, alert_level, trigger_value, threshold_value, impact_amt, owner_role, review_date, alert_status | A 字典三件套；06 技能包 scripts（kpi_baseline.py／cross_check.py） |
| 00杨炒饭 | 指挥派单、裁决、授权 | 指挥决策记录；预警闭环 | 任务派单、优先级、授权边界、裁决结论 | 指挥决策上游成果（只读参考，不复制结论） |

### 4.2 编号衔接
- 客户 CUST-、商机 OP-YYYYMMDD-、任务 TASK-、问题 ISS- 沿用既有规则；指标 KPI-、表 TBL-、质检 QC-、预警 ALT-、机会 GO-、复盘任务 T-、订单 ORD- 按基线第七节分配，落库前由 05杨炒锅 统一编号，不复用、不重排。

### 4.2.1 历史支持表 TBL-HIST / fact_hist_purchase 登记
- 定位：承接既有「历史采购明细表」11 列的历史公开采购记录，主键 hist_id、外键 cust_id；由 **02杨炒粉** 整理历史记录与客户画像、**05杨炒锅** 负责落库与字段维护，进 ODS→DWD 历史事实层。
- 边界：该表**不是订单表，不得计入销售额**；只服务客户画像、采购周期节奏观察与增长机会识别，不参与 KPI-PERF-01 销售额等成交口径指标计算；金额口径（预算/成交/框架单价/下浮率）分列存数，不与 DEAL/CONTRACT 混算。
- 代理演示：我方真实订单接入前，该表数据仅可作代理演示，结果须标注「代理演示·非我方成交口径」，不得与 fact_order 订单口径混算、互比或并入同一指标序列。

### 4.3 既有真实基线数字（可引用，须带文件名；【事实】）
- T01 商机台账 32 条、去重采购单位 31 家、预算可解析 21 条合计 1,381.99 万元（`商机台账_广东_20261127.xlsx` / sheet「商机台账」，字段「预算金额」）。
- 主台账商机 28 条（A2／B5／C2／D6／E13），预算可解析 11 条合计 1,555.65 万元；客户 2 家；历史采购 27 条；跟进任务 12 条（已完成 1）；真实销售订单 0 条（`台账汇总_20261127.xlsx` 各 sheet）。
- 待核实差异：任务书 1,323.22 万元 vs 复算 1,381.99 万元，差 58.77 万元；T01 32 条 vs 主台账 28 条，差 4 条；预算文本格式不一需归一化。

---

## 五、体系落地节奏

### 5.1 本轮（2026-11-27）建成
- 指标层：78 项指标字典三格式（MD/CSV/XLSX），七域分册、11 列齐全，公式与基线逐字一致。
- 体系层：四层地图、七域→十模块映射、治理规则、岗位—台账接口、风险边界（本总纲 + 映射 CSV）。
- 规则层：沿用基线编号规则、金额口径、分层阈值、预警四级、四档标注；既有台账字段与编号衔接确认。
- 数据现状：商机/客户/任务/质量台账以既有 Excel/CSV 过渡形态保留；成交类物理表为空表结构，不填虚构值。

### 5.2 下一轮补齐（按依赖排序）
1. **数据源授权接入**：京东后台、军网、G采通、BI 取数授权落实后，05杨炒锅 建 fact_order／fact_order_line／fact_sales_perf 入库管道；解锁 PERF/ORD/SKU 域成交类指标。
2. **物理表落地**：按 G 交付物字段定义，把现有过渡台账迁入 9 张物理表，补齐 stage、last_advance_date、first_deal_date、last_deal_date、promise_days、credit_days 等字段。
3. **历史序列补足**：积累 ≥12 个月连续数据后，解锁同比、环比、留存/流失、四象限、销售预测（模块10）类指标。
4. **质量闭环**：05杨炒锅 出 3 项待核实差异对照清单，06杨炒勺 复核闭环；逐字段缺失率/异常率脚本化复算。
5. **驾驶舱与模板**：I 驾驶舱按本总纲四层地图排指标位；J 复盘模板按十模块映射挂 KPI 编号。

---

## 六、体系风险与边界（未授权数据源导致当前算不出来的指标）

### 6.1 数据源授权现状
- 未授权取数：京东后台（JD）、军网（JW）、G采通、BI 看板；fact_order／fact_order_line／fact_sales_perf 本轮为空表；我方真实成交订单 0 条。
- 可复用过渡数据：商机台账、客户档案、跟进任务、历史公开采购明细、数据质量台账；其中历史采购明细为公开记录，不能当我方成交。

### 6.2 当前不可计算指标逐条列示

**（1）数据未接入（成交/业绩数据源未授权，共 69 项）**

- 业绩域：KPI-PERF-01 销售额、KPI-PERF-02 订单数、KPI-PERF-03 成交客户数、KPI-PERF-04 客单价、KPI-PERF-05 订单均价、KPI-PERF-06 目标完成率、KPI-PERF-07 目标缺口额、KPI-PERF-08 业绩同比、KPI-PERF-09 业绩环比、KPI-PERF-10 预计达成额、KPI-PERF-11 人均产出、KPI-PERF-12 单月波动偏离度。
- 客户域：KPI-CUST-01 存量客户数、KPI-CUST-02 新增客户数、KPI-CUST-03 客户贡献占比、KPI-CUST-04 客户集中度 CR3、KPI-CUST-05 客均品类数、KPI-CUST-06 平均采购间隔、KPI-CUST-07 M 金额分、KPI-CUST-08 F 频次分、KPI-CUST-09 R 活跃分、KPI-CUST-10 客户价值总分、KPI-CUST-11 客户分层、KPI-CUST-12 客户价值迁移。
- 订单域：KPI-ORD-01 履约完成率、KPI-ORD-02 订单取消率、KPI-ORD-03 退货退款率、KPI-ORD-04 平均交付周期、KPI-ORD-05 逾期交付率、KPI-ORD-06 订单金额中位数、KPI-ORD-07 单订单 SKU 行数、KPI-ORD-08 渠道结构占比、KPI-ORD-09 账期逾期率、KPI-ORD-10 大单占比。
- 商品域：KPI-SKU-01 SKU 销售额、KPI-SKU-02 SKU 销量、KPI-SKU-03 SKU 金额占比、KPI-SKU-04 品类金额占比、KPI-SKU-05 SKU 客户覆盖率、KPI-SKU-06 单 SKU 品类内集中度、KPI-SKU-07 关联共现次数、KPI-SKU-08 客均 SKU 数、KPI-SKU-09 在售品类数、KPI-SKU-10 SKU 四象限归类、KPI-SKU-11 复购 SKU 数。
- 漏斗域：KPI-FUNNEL-01 线索数、KPI-FUNNEL-05 整体商机转化率、KPI-FUNNEL-08 成交周期中位数、KPI-FUNNEL-09 预计成交价值、KPI-FUNNEL-10 商机按期动作率、KPI-FUNNEL-11 投标中标率。
- 增长与流失域：KPI-GROW-01 复购客户数、KPI-GROW-02 复购率、KPI-GROW-03 客户留存率、KPI-GROW-04 沉睡客户数、KPI-GROW-05 流失客户数、KPI-GROW-06 流失率、KPI-GROW-07 金额缩减率、KPI-GROW-08 采购间隔倍数、KPI-GROW-09 品类拓展率、KPI-GROW-10 客户净增长、KPI-GROW-11 增长机会潜在价值、KPI-GROW-12 销售开发评价分。
- 预警域：KPI-ALERT-01 预警条数、KPI-ALERT-02 红色预警 24h 定责率、KPI-ALERT-03 预警时限内响应率、KPI-ALERT-04 预警闭环率、KPI-ALERT-05 平均处置时长、KPI-ALERT-10 异常波动指标数。

**（2）字段未建（过渡台账可部分参照，物理表/关键字段待入库，共 9 项）**

- KPI-FUNNEL-02 有效商机数：等级字段现有台账可参照（A2/B5/C2/D6/E13），fact_opportunity 待入库。
- KPI-FUNNEL-03 阶段存量：八阶段 stage 字段未回填。
- KPI-FUNNEL-04 阶段转化率：阶段流转记录未建。
- KPI-FUNNEL-06 阶段停滞天数：last_advance_date 字段待回填。
- KPI-FUNNEL-07 停滞商机预算额：budget_amt 需文本归一化后入库。
- KPI-ALERT-06 关键字段缺失率：逐字段空值率待物理表全量记录复算。
- KPI-ALERT-07 数据异常记录率：异常率待物理表全量记录复算。
- KPI-ALERT-08 口径冲突未闭环数：现有 18 条 ISS 可参照，状态闭环口径待入库对齐。
- KPI-ALERT-09 跟进任务逾期率：12 条任务可参照，due_date 与分析日比对、fact_follow_task 待入库。

### 6.3 边界禁令
- 不得把商机预算/政采预算当销售额；不得用框架单价乘数量冒充合同额；无成本/供货价数据不得推算毛利、利润率。
- 不得引用未授权数据源的数字；无数据的指标写「待接入（数据源：…）」并说明缺什么，不得写「已完成」或用行业均值反推。
- 预测值单独成段，禁止写入实绩位；置信度低于中的预测只作参考，不进考核口径。

---

## 七、验收自查

1. ✅ 体系地图四层齐全：输入/产出/责任岗位/落表载体逐列写明。
2. ✅ 七域指标支撑十模块逐模块列 KPI 编号；映射 CSV 78 行全覆盖。
3. ✅ 治理规则覆盖唯一真源、版本、变更、冲突裁决、废弃指标处理。
4. ✅ 岗位—台账接口引用基线第二节真实文件路径与既有行数。
5. ✅ 落地节奏分本轮建成/下轮补齐；风险边界逐条列不可计算 KPI 编号（69 数据未接入 + 9 字段未建）。
6. ✅ 无虚构销售数据；真实数字带文件名口径；未授权数据源未取数。
