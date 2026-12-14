# A 炒炒军团经营指标字典（V1.0，基准日 2026-11-27）

> 责任岗位：06杨炒勺·销售复盘专员（主笔）；口径维护：00杨炒饭 批准，05杨炒锅 落表执行。
> 口径来源：00_口径规范\00_口径基线_作业规范_20261127.md（第八节「核心指标总表」为唯一真源，公式逐字照抄；第一～七、九～十二节阈值、金额口径、预警四级、编号规则、字段名为硬约束）。
> 依赖：06 岗位技能包 `references\analysis-modules.md`（十模块阈值与常见误用）、`references\output-standard.md`（十段式）。

## 一、目的与适用范围

本字典是炒炒军团经营分析体系的指标唯一登记处：全队所有分析报告、驾驶舱、复盘模板引用指标时，只写「KPI 编号 + 中文名」，公式一律指向本字典，不得自行重写公式。
本轮性质为建体系、建结构、建规则、建模板；真实订单/业绩数据尚未接入（京东后台/军网/G采通/BI 均未授权取数），除既有台账可复算的真实数字外，本字典不产出经营结论、不编造销售数据。

## 二、指标总览

| 域代码 | 域名 | 指标数 | 责任主岗 | 更新频率说明 |
|---|---|---|---|---|
| PERF | 业绩域 | 12 | 06杨炒勺 | 日更实绩与订单计数；周更完成率/缺口/环比/预测；月更同比/人均/偏离度。 |
| CUST | 客户域 | 12 | 02杨炒粉 | 周更存量/活跃分；月更新增/贡献/打分/分层；季更价值迁移。 |
| ORD | 订单域 | 10 | 04杨炒蛋 | 周更履约/取消/逾期/账期；月更退货/周期/中位数/行数/渠道/大单。 |
| SKU | 商品域 | 11 | 06杨炒勺 | 周更 SKU 销量/销售额；月更占比/覆盖/集中度/共现/复购；季更四象限。 |
| FUNNEL | 漏斗域 | 11 | 01杨炒面 | 周更线索/存量/停滞/预算/按期动作；月更整体转化；季更成交周期/中标率。 |
| GROW | 增长与流失域 | 12 | 02杨炒粉 | 周更沉睡；月更复购/留存/流失/缩减/间隔/净增长/机会价值；季更品类拓展/开发评价分。 |
| ALERT | 预警域 | 10 | 06杨炒勺 | 日更预警条数/红色定责；周更 SLA/闭环/缺失率/异常率/冲突/任务逾期；月更处置时长/异常指标数。 |
| 合计 | — | 78 | — | 七域均 ≥6 项 |

### 2.1 金额口径与通用硬约束（基线第三/六/九节）

- 六类金额口径：BUDGET 预算／DEAL 成交额／CONTRACT 合同额／FRAME_UNIT 框架单价／DISCOUNT 下浮率／QUOTE 报价；不同口径不相加、不互比、不同比；商机金额与政采预算永远不计入销售额。
- 渠道枚举：JW 军网／JD 京东慧采/京东自营（含厂直）／GOV 政府采购平台／ENT 其他企业采购／DIRECT 线下直签。
- 金额统一以元入库存数，报表可折万元但须标单位；时间窗明写起止日期，同比用去年同起止日，不同时间窗不混算。
- 预警四级：红色（24h 内定责到岗）／橙色（3 个工作日内出方案）／黄色（本周内纳入跟进）／灰色（先补数，不下结论）。
- 物理表名（基线第九节，不得改名合并）：dim_customer／fact_order／fact_order_line／dim_sku／fact_sales_perf／fact_opportunity／fact_follow_task／fact_alert／fact_data_quality。
- 支持表 TBL-HIST / `fact_hist_purchase`：历史公开采购记录（承接既有「历史采购明细表」11 列，主键 hist_id、外键 cust_id）；**不是订单表，不得计入销售额**，金额口径单列预算/成交/框架单价/下浮率，不与 DEAL/CONTRACT 混算。
- 岗位枚举：00杨炒饭／01杨炒面／02杨炒粉／03杨炒饼／04杨炒蛋／05杨炒锅／06杨炒勺。

## 8.1 业绩域 PERF

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-PERF-01 | 销售额 | AMT_SALES | 统计期内我方已成交订单的总金额，是业绩规模的主指标。 | Σ order_amt（按 order_id 去重后求和） | 时间窗：明写起止日期，同比用去年同起止日；金额口径：单一口径（DEAL 或 CONTRACT，二者不混），单位元；主体范围：本军团全部有效订单，按客户归并规则合并母子/本部与直属单位。 | fact_order.order_amt；fact_order.order_id；fact_order.amt_kind；fact_order.deliver_status | 日 | 06杨炒勺 | 单月销售额偏离近 6 个月（不含当月）均值 ±25% 触发异常波动；单月业绩同比降 >40% 触发红色预警。 | 把政采/商机预算（BUDGET）、框架单价（FRAME_UNIT）、下浮率（DISCOUNT）、报价（QUOTE）计入销售额；DEAL 与 CONTRACT 口径混用相加。 |
| KPI-PERF-02 | 订单数 | ORD_CNT | 统计期内有效成交订单的笔数，反映成交活跃度。 | COUNT(DISTINCT order_id) | 时间窗：明写起止日期；金额口径：不涉金额，订单状态口径锁定；主体范围：剔除已取消订单；退货单保留订单另计，不与有效订单混算。 | fact_order.order_id；fact_order.deliver_status；fact_order.cancel_reason | 日 | 06杨炒勺 | 订单数环比异常跳水（对照近 6 期分布）进入黄色观察；取消/退货占比异常升高时联动 KPI-ORD-02/03。 | 把已取消订单、退货单计入有效订单数；同一订单多 SKU 行被重复计为多笔订单。 |
| KPI-PERF-03 | 成交客户数 | CUST_DEAL_CNT | 统计期内有至少一笔有效订单的去重客户数量。 | COUNT(DISTINCT cust_id WHERE 窗内有有效订单) | 时间窗：与 KPI-PERF-01 同窗；金额口径：不涉金额；主体范围：按客户归并规则（母子公司、机关本部与直属单位、分局/支队是否合并须写明，未合并按最小主体）去重。 | fact_order.cust_id；dim_customer.cust_id；dim_customer.merge_flag；dim_customer.parent_cust_id | 日 | 06杨炒勺 | 成交客户数环比下降进入黄色；A 类客户连续 2 周期无单触发红色预警。 | 未做客户归并导致同一单位重复计数；把仅询价/未成交客户计入成交客户。 |
| KPI-PERF-04 | 客单价 | AVG_AMT_PER_CUST | 平均每个成交客户贡献的销售额，衡量客户产出规模。 | AMT_SALES ÷ CUST_DEAL_CNT | 时间窗：与销售额、成交客户数同窗；金额口径：与 KPI-PERF-01 同一 DEAL/CONTRACT 口径；主体范围：分母为窗内成交客户数（去重），非订单数。 | fact_order.order_amt；fact_order.cust_id；dim_customer.cust_id | 月 | 06杨炒勺 | 客单价显著低于同期均值且订单量上升 → 低价内卷，黄色并核查报价授权；单客户金额降 >50% 触发橙色。 | 分母误用订单数（与订单均价混淆）；销售额口径与客户归并规则前后不一致。 |
| KPI-PERF-05 | 订单均价 | AVG_AMT_PER_ORD | 平均每笔有效订单的金额，衡量单笔订单规模。 | AMT_SALES ÷ ORD_CNT | 时间窗：与销售额、订单数同窗；金额口径：与 KPI-PERF-01 同一口径；主体范围：分母为有效订单数（剔除已取消），须与客单价并列报并标清分母。 | fact_order.order_amt；fact_order.order_id；fact_order.deliver_status | 月 | 06杨炒勺 | 订单均价被大单拉偏时，须并列 KPI-ORD-06 订单金额中位数；均价异常波动进黄色观察。 | 把客单价当订单均价；用含取消订单的订单数做分母。 |
| KPI-PERF-06 | 目标完成率 | TGT_ACH_RATE | 实绩占同期目标额的比例，衡量目标达成进度。 | 实绩 ÷ 同期目标额 | 时间窗：同期目标与实绩同窗、同起止；金额口径：实绩与目标同一金额口径；主体范围：按人/渠道/军团汇总，无目标额时记「无法计算」。 | fact_sales_perf.actual_amt；fact_sales_perf.target_amt；fact_sales_perf.period_start；fact_sales_perf.period_end；fact_sales_perf.sales_id | 周 | 06杨炒勺 | 完成率 <80% 且剩余时间 <1/3 → 缺口红色；80%~95% → 橙色；目标缺口 >20% 且剩余时间 <1/4 触发红色。 | 无目标额时用去年同期实绩代替目标；目标与实绩时间窗或金额口径不一致。 |
| KPI-PERF-07 | 目标缺口额 | GAP_AMT | 同期目标额与实绩的差额，负值表示超额完成。 | 同期目标额 − 实绩（负值为超额） | 时间窗：与完成率同窗同口径；金额口径：目标额与实绩同口径；主体范围：与 KPI-PERF-06 同一汇总维度。 | fact_sales_perf.target_amt；fact_sales_perf.actual_amt；fact_sales_perf.period_type | 周 | 06杨炒勺 | 缺口 >20% 且剩余时间 <1/4 触发红色；缺口 >1/3 周期仍未收窄升级橙色。 | 缺口与完成率不同口径/不同时间窗；把预测达成额当实绩填入口径。 |
| KPI-PERF-08 | 业绩同比 | YOY_RATE | 本期相对去年同期的业绩变化幅度，剔除季节性观察趋势。 | (本期 − 去年同期) ÷ 去年同期 | 时间窗：同比用去年同起止日，不按自然年对齐；金额口径：本期与同期同口径；主体范围：同汇总维度；无去年同期数据不报同比。 | fact_sales_perf.actual_amt；fact_sales_perf.period_start；fact_sales_perf.period_end | 月 | 06杨炒勺 | 单月业绩同比降 >40% 触发红色预警；同比降幅 20%~40% 进橙色观察。 | 时间窗未按同起止日对齐；去年同期口径与本期不一致；无同期数据硬算同比。 |
| KPI-PERF-09 | 业绩环比 | PERIOD_GROWTH | 本期相对上一等长周期的业绩变化幅度，观察短期走势。 | (本期 − 上期) ÷ 上期 | 时间窗：上期长度必须与本期等长；金额口径：两期同口径；主体范围：同汇总维度。 | fact_sales_perf.actual_amt；fact_sales_perf.period_start；fact_sales_perf.period_end | 周 | 06杨炒勺 | 环比降幅显著超过近 6 期波动区间进入黄色；连续两期负增长升级橙色。 | 上期长度与本期不等长（如用整月对比单周）；两期金额口径混用。 |
| KPI-PERF-10 | 预计达成额 | FORECAST_ACH | 基于当前实绩与近期日均节奏外推的周期末预计达成，属预测值。 | 实绩 + 近 8 周日均销售额 × 剩余自然日 | 时间窗：近 8 周为节奏基准，剩余自然日按分析日至周期末；金额口径：与实绩同口径；主体范围：同汇总维度；预测值禁止写入实绩位，须标【预测】。 | fact_sales_perf.actual_amt；fact_order.order_date；fact_order.order_amt | 周 | 06杨炒勺 | 预计达成低于目标额 20% 以上触发缺口预警；置信度低于中的预测只作参考，不进考核口径。 | 用全期日均（被大单拉偏）代替近 8 周日均；把预测值填进「本期销售额」实绩列；未写方法、假设与置信度。 |
| KPI-PERF-11 | 人均产出 | REV_PER_HEAD | 平均每名在岗业务员贡献的销售额，衡量人效规模。 | AMT_SALES ÷ 在岗业务员数（去重 sales_id） | 时间窗：与销售额同窗；金额口径：与销售额同口径；主体范围：分母为去重 sales_id 的在岗人数，实习/离职按在岗天数折算须写明。 | fact_order.sales_id；fact_sales_perf.sales_id；fact_sales_perf.actual_amt | 月 | 06杨炒勺 | 人均产出与覆盖客户数背离（覆盖高产出低）→ 黄色，查商机质量与转化，不直接判能力问题。 | 分母含非在岗/未折算人员；只按销售额评价个人能力（违反模块6结构描述规则）。 |
| KPI-PERF-12 | 单月波动偏离度 | MONTH_DEVIATION | 当月销售额相对近 6 个月（不含当月）均值的偏离程度，识别异常波动。 | 当月销售额 ÷ 近 6 个月（不含当月）均值 − 1 | 时间窗：基准为近 6 个月且不含当月；金额口径：各月同口径；主体范围：同汇总维度；样本不足 6 个月须注明。 | fact_sales_perf.actual_amt；fact_sales_perf.period_type；fact_sales_perf.period_end | 月 | 06杨炒勺 | 偏离 ±25% 触发异常波动，须给成因候选（客户结构/商品结构/渠道/执行四类）。 | 基准月含当月；样本不足 6 个月仍按 ±25% 判定；把一次性大单污染未剔除。 |

## 8.2 客户域 CUST

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-CUST-01 | 存量客户数 | CUST_CNT | 当前处于有效状态的去重客户数量，衡量客户盘子规模。 | COUNT(DISTINCT cust_id WHERE cust_status='有效') | 时间窗：分析日快照；金额口径：不涉金额；主体范围：排除已合并/作废客户，归并规则全程一致。 | dim_customer.cust_id；dim_customer.cust_status；dim_customer.merge_flag | 周 | 02杨炒粉 | 存量客户数异常减少（合并/作废集中）进黄色核对；客户归并规则变更须留痕。 | 把已合并/作废客户计入存量；母子公司未归并重复计数。 |
| KPI-CUST-02 | 新增客户数 | NEW_CUST_CNT | 统计期内首次成交的客户数量，衡量新客开发成果。 | COUNT(cust_id WHERE first_deal_date ∈ 时间窗) | 时间窗：以首次成交日（first_deal_date）落入时间窗判定，不以建档日；金额口径：不涉金额；主体范围：去重 cust_id。 | dim_customer.first_deal_date；dim_customer.cust_id；fact_order.cust_id | 月 | 02杨炒粉 | 新增客户数连续两期为 0 进黄色；新进入客户首单 ≤6 个月须打 `新进入` 标签。 | 以建档日代替首次成交日；同一客户多次首单记录重复计数。 |
| KPI-CUST-03 | 客户贡献占比 | CUST_CONTRIB | 单个客户销售额占军团总销售额的比例，衡量客户贡献结构。 | 单客户销售额 ÷ AMT_SALES | 时间窗：与同窗销售额一致；金额口径：与销售额同口径；主体范围：单客户口径，须标客户归并规则。 | fact_order.cust_id；fact_order.order_amt；dim_customer.cust_id | 月 | 06杨炒勺 | 单客户金额降 >50% 触发橙色；单一客户占比过高联动 KPI-CUST-04 集中度观察。 | 客户未归并导致占比拆分失真；分母口径与分子不一致。 |
| KPI-CUST-04 | 客户集中度 CR3 | CR3 | 销售额前 3 大客户合计占比，衡量客户集中风险，同时报 CR1/CR5。 | Top3 客户销售额合计 ÷ AMT_SALES | 时间窗：与同窗销售额一致；金额口径：同销售额口径；主体范围：按归并后客户排名，同时报 CR1/CR5。 | fact_order.cust_id；fact_order.order_amt；dim_customer.cust_id | 月 | 06杨炒勺 | CR3 过高（对照近 6 期分布）进黄色；头部客户流失风险联动红色预警。 | 只报 CR3 不报 CR1/CR5；客户归并口径前后不一导致排名偏差。 |
| KPI-CUST-05 | 客均品类数 | CAT_PER_CUST | 平均每个成交客户覆盖的品类数量，衡量客户横向渗透深度。 | Σ各客户去重品类数 ÷ CUST_DEAL_CNT | 时间窗：与成交客户同窗；金额口径：不涉金额；主体范围：品类按 cat_id 去重，分母为成交客户数。 | fact_order_line.cat_id；fact_order.cust_id；dim_customer.cust_id | 月 | 02杨炒粉 | 客均品类数环比下降进黄色，查是否单品替代；品类缩减联动模块3。 | 品类未按 cat_id 去重；分母误用订单数；与客均 SKU 数混淆。 |
| KPI-CUST-06 | 平均采购间隔 | AVG_INTERVAL_DAYS | 客户相邻两次采购的平均间隔天数，是沉睡/流失判定的基准。 | Σ相邻两次采购间隔天数 ÷ (采购笔数 − 1) | 时间窗：客户历史全周期（近 12 月为主）；金额口径：不涉金额；主体范围：同一客户采购笔数 ≥2 才计算，否则记「样本不足」；正式口径取我方成交订单（fact_order）。 | fact_order.cust_id；fact_order.order_date；dim_customer.avg_interval_days；fact_hist_purchase.hist_id（仅代理演示） | 月 | 02杨炒粉 | 本次间隔 >1.5×平均间隔列入黄色观察；样本 <5 家时分层改用分位法并注明。 | 笔数 =1 仍强算间隔；跨客户混合计算间隔；用工作日代替自然日间隔；不得用历史公开采购记录（fact_hist_purchase）替代订单口径出正式结论——历史记录仅可作代理演示，须标注「代理演示·非我方成交口径」，不得与订单口径混算、互比或并入同一间隔序列。 |
| KPI-CUST-07 | M 金额分 | M_SCORE | 客户在金额贡献维度的 0–3 打分，供价值分层使用。 | 按第五节 M 阈值表打分（0–3） | 时间窗：近 12 月（或同窗）；金额口径：同一成交口径；主体范围：均值与 σ 用同口径样本计算；样本 <5 家改用 Top10% 分位并注明。 | dim_customer.m_score；fact_order.cust_id；fact_order.order_amt | 月 | 02杨炒粉 | 打分阈值（≥均值+1σ 或 Top10%／均值~均值+1σ／0~均值／0 或仅询价）不得自改；样本不足须注明分位法。 | 只按金额排名定级（违反模块2）；均值/σ 样本口径不一致；仅询价客户误给正分。 |
| KPI-CUST-08 | F 频次分 | F_SCORE | 客户在采购频次维度的 0–3 打分，供价值分层使用。 | 近 12 月采购笔数按阈值打分（0–3） | 时间窗：近 12 月；金额口径：不涉金额；主体范围：按成交订单笔数；年度集中采购型须叠加标签，不得仅凭 F 低判 D。 | dim_customer.f_score；fact_order.cust_id；fact_order.order_date；dim_customer.tier_tags | 月 | 02杨炒粉 | F=0 且 R=0 进入 D 层候选；年度集中采购型 F≤1 不得直接判 D。 | 把年度一次集中采购客户用低频次误判为 D；统计窗口不是近 12 月。 |
| KPI-CUST-09 | R 活跃分 | R_SCORE | 客户在活跃度维度的 0–3 打分，按距最近成交天数判定。 | 距今未采购天数（分析日 − last_deal_date）按阈值打分（0–3） | 时间窗：分析日须写死并全篇一致；金额口径：不涉金额；主体范围：同一客户；阈值 ≤90 天／91–180 天／181–365 天／>365 天。 | dim_customer.r_score；dim_customer.last_deal_date | 周 | 02杨炒粉 | R=0 且 F≤1 进入 D 层候选；沉睡/流失判定联动 KPI-GROW-04/05。 | 分析日前后不一致导致 R 分漂移；用建档日代替最近成交日。 |
| KPI-CUST-10 | 客户价值总分 | CFR_SCORE | M/F/R 三维打分之和（0–9 整数），客户分层的输入。 | M_SCORE + F_SCORE + R_SCORE | 时间窗：三维同窗、同一分析日；金额口径：随 M 维；主体范围：同一客户；三项均为整数，总分不出现非整数。 | dim_customer.cfr_score；dim_customer.m_score；dim_customer.f_score；dim_customer.r_score | 月 | 02杨炒粉 | 总分 6.5 等非整数不出现；A 级需同时满足子条件之一，缺一降级为 B。 | 三维打分口径不同窗；把非整数总分四舍五入；忽略 A 级双条件。 |
| KPI-CUST-11 | 客户分层 | CUST_TIER | 按第五节判定表自上而下命中即止，输出 A/B/C/D 等级。 | 按第五节判定表自上而下命中即止 | 时间窗：与总分同窗；金额口径：随分层；主体范围：未合并按最小主体；附加标签（年度集中采购型/比价型/单一品类/多品类/新进入）一并标注。 | dim_customer.cust_tier；dim_customer.cfr_score；dim_customer.m_score；dim_customer.f_score；dim_customer.r_score；dim_customer.tier_tags | 月 | 02杨炒粉 | A 核心战略／B 高潜增长／C 稳定维护／D 低活跃风险；新客户首单 ≤6 个月 A 级需人工复核。 | 只按金额定核心客户；判定未自上而下命中即止；年度集中采购型/新进入标签遗漏。 |
| KPI-CUST-12 | 客户价值迁移 | DELTA_CFR | 本期相对上期客户价值总分的升降，附迁移矩阵观察层级流动。 | 本期 CFR_SCORE − 上期 CFR_SCORE | 时间窗：本期与上期等长、同分析日；金额口径：同分层口径；主体范围：同客户；升/降级须给迁移矩阵。 | dim_customer.cfr_score；dim_customer.cust_id；dim_customer.updated_at | 季 | 06杨炒勺 | 跨级下降（A→C/D）进橙色；连续两期降级升级红色候选。 | 两期客户归并规则不一致；只看分数差不出迁移矩阵。 |

## 8.3 订单域 ORD

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-ORD-01 | 履约完成率 | FULFILL_RATE | 有效订单中已签收的比例，衡量交付履约水平。 | 已签收订单数 ÷ 有效订单数 | 时间窗：下单/签收落在统计窗；金额口径：不涉金额；主体范围：有效订单=剔除已取消；分母为有效订单数。 | fact_order.deliver_status；fact_order.order_id；fact_order.sign_date | 周 | 04杨炒蛋 | 履约完成率低于近期均值进黄色；批量未交付升级橙色并定位阻塞环节。 | 分母含已取消订单；把在途/待发货计入已签收。 |
| KPI-ORD-02 | 订单取消率 | CANCEL_RATE | 下单总数中已取消订单的比例，客户取消与库存取消分开统计。 | 已取消订单数 ÷ 下单总数 | 时间窗：下单日落窗；金额口径：不涉金额；主体范围：客户取消与库存/供货取消分开统计，不合并成单一比率。 | fact_order.cancel_reason；fact_order.deliver_status；fact_order.order_id | 周 | 04杨炒蛋 | 取消率环比异常升高进黄色；库存/供货侧集中取消升级橙色，转 04 核验供货。 | 客户取消与库存取消混算；取消订单仍计入有效订单。 |
| KPI-ORD-03 | 退货退款率 | RETURN_RATE | 已交付订单中发生退货/退款的比例，金额口径同步报退货金额占比。 | 发生退货/退款订单数 ÷ 已交付订单数 | 时间窗：交付/退货日落窗；金额口径：同步报退货金额占比；主体范围：分母为已交付订单数。 | fact_order.return_flag；fact_order.deliver_status；fact_order.order_amt；fact_order.order_id | 月 | 04杨炒蛋 | 退货退款率高于近期均值进黄色；集中于单 SKU/单客户联动商品与客户模块核查。 | 只报订单笔数占比不报金额占比；分母用下单总数而非已交付数。 |
| KPI-ORD-04 | 平均交付周期 | AVG_LEAD_DAYS | 下单到签收的平均自然日时长，衡量交付速度。 | Σ(签收日 − 下单日) ÷ 已签收订单数 | 时间窗：已签收订单；金额口径：不涉金额；主体范围：自然日，不是工作日；分母为已签收订单数。 | fact_order.sign_date；fact_order.order_date；fact_order.order_id；fact_order.deliver_status | 月 | 04杨炒蛋 | 平均交付周期显著长于承诺时效联动 KPI-ORD-05；周期异常拉长进黄色。 | 用工作日计算；分母含未签收订单；跨时区/日期口径不一致。 |
| KPI-ORD-05 | 逾期交付率 | LATE_DELIVER_RATE | 已交付订单中超出承诺时效交付的比例。 | 超承诺时效交付订单数 ÷ 已交付订单数 | 时间窗：已交付订单；金额口径：不涉金额；主体范围：承诺时效取订单字段 promise_days；分母为已交付订单数。 | fact_order.promise_days；fact_order.sign_date；fact_order.order_date；fact_order.deliver_status | 周 | 04杨炒蛋 | 逾期交付率升高进黄色；批量逾期影响客户续约风险升级橙色。 | 承诺时效字段缺失仍判定逾期；分母用全部下单订单。 |
| KPI-ORD-06 | 订单金额中位数 | MED_ORD_AMT | 订单金额的中位数，与均价并列防止大单拉偏。 | median(order_amt) | 时间窗：与同窗订单一致；金额口径：与销售额同口径；主体范围：有效订单（剔除已取消）。 | fact_order.order_amt；fact_order.order_id；fact_order.deliver_status | 月 | 06杨炒勺 | 中位数与均价差距过大说明大单拉偏，须并列两值并说明分布。 | 只报均价不报中位数；样本含取消/退货异常单。 |
| KPI-ORD-07 | 单订单 SKU 行数 | AVG_LINES_PER_ORD | 平均每笔订单包含的 SKU 行数量，衡量订单饱满度。 | Σ订单行数 ÷ 订单数 | 时间窗：同窗订单；金额口径：不涉金额；主体范围：以 TBL-ORDL（fact_order_line）行数计。 | fact_order_line.line_id；fact_order_line.order_id；fact_order.order_id | 月 | 06杨炒勺 | 行数环比异常下降进黄色；与客均 SKU 数联动看组合销售。 | 把同一 SKU 多行（分批）重复计为多 SKU；分母误用客户数。 |
| KPI-ORD-08 | 渠道结构占比 | CHANNEL_SHARE | 单一渠道销售额占军团总销售额的比例，观察渠道集中度。 | 单渠道销售额 ÷ AMT_SALES | 时间窗：与同窗销售额一致；金额口径：同销售额口径；主体范围：渠道枚举 JW/JD/GOV/ENT/DIRECT。 | fact_order.platform_channel；fact_order.order_amt；fact_order.order_id | 月 | 06杨炒勺 | 单渠道占比 >70% 触发橙色渠道集中风险；渠道客单价显著偏低且单量上升标黄并核查报价授权。 | 渠道自造枚举；不同口径金额混入渠道汇总；缺失授权渠道估算占比。 |
| KPI-ORD-09 | 账期逾期率 | AR_OVERDUE_RATE | 应回款订单中逾期未回款的比例，衡量回款风险。 | 逾期未回款订单数 ÷ 应回款订单数 | 时间窗：分析日快照；金额口径：不涉金额；主体范围：账期以 credit_days 计算；分母为应回款订单数。 | fact_order.ar_due_date；fact_order.ar_paid_date；fact_order.credit_days；fact_order.order_id | 周 | 04杨炒蛋 | 账期逾期触发橙色预警；逾期金额集中于单客户升级红色候选。 | 未按 credit_days 起算账期；分母含尚未到账期订单。 |
| KPI-ORD-10 | 大单占比 | BIG_ORDER_SHARE | 单笔达阈值金额的订单合计占销售额比例，观察大单依赖度。 | 单笔 ≥ 阈值金额的订单合计 ÷ AMT_SALES | 时间窗：与同窗销售额一致；金额口径：同销售额口径；主体范围：阈值默认 100 万元，可配置并写明。 | fact_order.order_amt；fact_order.order_id | 月 | 06杨炒勺 | 大单占比过高（依赖少数大单）进黄色；单笔大额异常突增 >300% 且非常规周期先标灰色核实录入。 | 阈值不写明；把框架单价/预算口径大单计入；大单剔除污染未说明。 |

## 8.4 商品域 SKU

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-SKU-01 | SKU 销售额 | SKU_AMT | 按 SKU 汇总的成交金额，商品排名与结构分析的基础。 | Σ line_amt GROUP BY sku_id | 时间窗：同窗订单行；金额口径：与订单口径一致（DEAL/CONTRACT 不混）；主体范围：按 sku_id 分组，退货行按规则扣减并注明。 | fact_order_line.line_amt；fact_order_line.sku_id；fact_order_line.order_id | 周 | 06杨炒勺 | SKU 金额排名异动进黄色；单品类金额同比降 >30% 触发橙色核查替代/流失。 | 成本缺失时推算毛利；不同金额口径金额相加；退货行未扣减。 |
| KPI-SKU-02 | SKU 销量 | SKU_QTY | 按 SKU 汇总的销售数量，四象限与备货分析基础。 | Σ qty GROUP BY sku_id | 时间窗：同窗订单行；金额口径：不涉金额；主体范围：单位混装须先折算最小销售单位（unit/pkg_qty）。 | fact_order_line.qty；fact_order_line.unit；dim_sku.pkg_qty；fact_order_line.sku_id | 周 | 06杨炒勺 | 销量骤降进黄色；四象限横轴取销量中位数为界。 | 混装单位未折算直接加总；赠品/试样计入销量。 |
| KPI-SKU-03 | SKU 金额占比 | SKU_AMT_SHARE | 单个 SKU 销售额占军团总销售额比例，全部 SKU 合计须=100%。 | SKU_AMT ÷ AMT_SALES | 时间窗：同窗；金额口径：同销售额口径；主体范围：按 sku_id；未归类 SKU 单列「未分类」。 | fact_order_line.line_amt；fact_order_line.sku_id；fact_order.order_amt | 月 | 06杨炒勺 | 占比合计不等于 100% 说明口径/去重有误，须回查；单 SKU 占比 >50% 触发黄色集中度关注。 | 分母口径与分子不一致；未分类 SKU 漏统导致合计不足 100%。 |
| KPI-SKU-04 | 品类金额占比 | CAT_AMT_SHARE | 各品类销售额占总销售额比例，观察品类结构。 | Σ品类销售额 ÷ AMT_SALES | 时间窗：同窗；金额口径：同销售额口径；主体范围：按 cat_id 归类，未归类单列「未分类」。 | fact_order_line.cat_id；fact_order_line.line_amt；fact_order.order_amt | 月 | 06杨炒勺 | 单品类降 >30% 触发橙色；品类结构环比剧变进黄色核查。 | 品类归类口径前后不一；把未分类 SKU 强行摊入现有品类。 |
| KPI-SKU-05 | SKU 客户覆盖率 | SKU_CUST_COVER | 买过某 SKU 的客户数占成交客户数比例，衡量商品扩散面。 | 买过该 SKU 的客户数 ÷ CUST_DEAL_CNT | 时间窗：同窗；金额口径：不涉金额；主体范围：分母为成交客户数（CUST_DEAL_CNT），非全部存量客户。 | fact_order_line.sku_id；fact_order.cust_id；fact_order_line.order_id | 月 | 06杨炒勺 | 覆盖率 <10% 但金额高的 SKU → 推广机会；覆盖率下降进黄色。 | 分母误用存量客户总数；同一客户重复计数。 |
| KPI-SKU-06 | 单 SKU 品类内集中度 | SKU_CONC_IN_CAT | 某 SKU 销售额占其所属品类销售额比例，识别断供/依赖风险。 | 该 SKU 销售额 ÷ 所属品类销售额 | 时间窗：同窗；金额口径：同销售额口径；主体范围：同一 cat_id 内比较。 | fact_order_line.sku_id；fact_order_line.cat_id；fact_order_line.line_amt | 月 | 06杨炒勺 | >50% 触发断供风险（橙色）；须并列备选 SKU/供货核验结论。 | 跨品类比较集中度；分母品类销售额口径不一致。 |
| KPI-SKU-07 | 关联共现次数 | SKU_CO_OCCUR | 两个 SKU 在同一订单内共同出现的次数，输出组合 Top10。 | COUNT(DISTINCT order_id WHERE 同单含 A 与 B) | 时间窗：同窗订单；金额口径：不涉金额；主体范围：按去重 order_id 计，组合 Top10 列示。 | fact_order_line.sku_id；fact_order_line.order_id | 月 | 06杨炒勺 | 高频共现组合用于搭售建议；低频但高额组合进潜力观察。 | 同一订单重复行重复计数；把同客户不同单误判为同单共现。 |
| KPI-SKU-08 | 客均 SKU 数 | SKU_PER_CUST | 平均每个成交客户购买的去重 SKU 数量，与客均品类数并列。 | COUNT(DISTINCT sku_id) ÷ CUST_DEAL_CNT | 时间窗：同窗；金额口径：不涉金额；主体范围：sku_id 去重，分母为成交客户数。 | fact_order_line.sku_id；fact_order.cust_id；fact_order_line.order_id | 月 | 06杨炒勺 | 客均 SKU 数下降进黄色，查单品替代；与 KPI-CUST-05 并列解读。 | 与客均品类数混淆；分母误用订单数。 |
| KPI-SKU-09 | 在售品类数 | CAT_CNT | 窗内有成交的去重品类数量，与主数据品类总数分开报。 | COUNT(DISTINCT cat_id WHERE 窗内有成交) | 时间窗：同窗；金额口径：不涉金额；主体范围：仅窗内有成交的品类；主数据在售品类总数另报。 | fact_order_line.cat_id；dim_sku.cat_id | 月 | 06杨炒勺 | 在售品类数收缩进黄色；品类拓展联动 KPI-GROW-09。 | 把主数据未成交品类计入在售品类；品类编码未归并导致虚高。 |
| KPI-SKU-10 | SKU 四象限归类 | SKU_QUADRANT | 以销量与金额增速中位数为界，把 SKU 归入核心/现金牛/潜力/淘汰四类。 | 横轴销量、纵轴金额增速，各自取中位数为界 | 时间窗：本期与上期可比；金额口径：金额增速同口径；主体范围：有成交 SKU；四类：核心/现金牛/潜力/淘汰。 | fact_order_line.sku_id；fact_order_line.qty；fact_order_line.line_amt；dim_sku.sku_status | 季 | 06杨炒勺 | 淘汰类停推需 03杨炒饼 确认授权与资质；潜力类试点推 3 家客户验证复购。 | 中位数界值用均值代替；无成本数据时误判毛利象限；增速样本不足仍强行归类。 |
| KPI-SKU-11 | 复购 SKU 数 | SKU_REPEAT_CNT | 出现在 ≥2 个不同订单中的去重 SKU 数量，与客户复购区分。 | COUNT(DISTINCT sku_id WHERE 出现在 ≥2 个不同订单) | 时间窗：同窗；金额口径：不涉金额；主体范围：按不同 order_id 计，非同一客户多次购买。 | fact_order_line.sku_id；fact_order_line.order_id | 月 | 06杨炒勺 | 复购 SKU 占比下降进黄色；与 KPI-GROW-01 客户复购区分口径。 | 把同单多次行/同一客户重复下单误判为 SKU 复购；与客户复购指标混用。 |

## 8.5 漏斗域 FUNNEL

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-FUNNEL-01 | 线索数 | LEAD_CNT | 窗内新增的线索数量；线索≠商机，未评级前不计入商机。 | COUNT(lead_id) 窗内新增 | 时间窗：窗内新增；金额口径：不涉金额；主体范围：未评级线索单列，不并入有效商机。 | fact_opportunity.opp_id；fact_opportunity.opp_status；fact_opportunity.source_channel | 周 | 01杨炒面 | 线索转商机断裂进黄色；线索质量偏低联动核验状态核查。 | 把线索当商机计入转化率；线索与商机去重键混用。 |
| KPI-FUNNEL-02 | 有效商机数 | QUAL_OPP_CNT | 等级属 A/B/C 且未过期的商机数量，漏斗转化率分母基准。 | COUNT(opp_id WHERE opp_grade ∈ A/B/C 且未过期) | 时间窗：分析日快照；金额口径：不涉金额；主体范围：过期/排除单列，不混算转化率；等级 A/B/C 为有效，D 排除、E 过期。 | fact_opportunity.opp_id；fact_opportunity.opp_grade；fact_opportunity.opp_status | 周 | 01杨炒面 | 有效商机存量骤减进黄色；停滞商机联动 KPI-FUNNEL-06。 | 把 D/E 级商机计入有效商机；过期存档商机混入转化率分母。 |
| KPI-FUNNEL-03 | 阶段存量 | STAGE_STOCK | 固定八阶段各自停留的商机数量，观察漏斗分布与卡点。 | COUNT(opp_id) GROUP BY stage | 时间窗：分析日快照；金额口径：不涉金额；主体范围：固定八阶段：线索→有效商机→客户接触→需求确认→报价→成交→交付→复购；未记录阶段不得假设已完成。 | fact_opportunity.stage；fact_opportunity.opp_id；fact_opportunity.stage_enter_date | 周 | 01杨炒面 | 某阶段存量堆积、推进缓慢进黄色；卡点阶段联动停滞天数核查。 | 台账没有的阶段被假设已完成；阶段枚举自造；跨阶段重复计数。 |
| KPI-FUNNEL-04 | 阶段转化率 | STAGE_CONV | 相邻阶段间的商机转化比例，须逐阶段报，不得只报整体。 | 下一阶段商机数 ÷ 本阶段商机数 | 时间窗：同窗进入与转出；金额口径：不涉金额；主体范围：逐阶段计算；过期/排除/流标/废标/单一来源单列。 | fact_opportunity.stage；fact_opportunity.opp_id；fact_opportunity.last_advance_date | 周 | 06杨炒勺 | 某阶段转化率显著低于历史水平进黄色；卡点阶段定位阻塞项（标书/CA/资质/授权/型号）。 | 只报整体转化率不报逐阶段；分母含过期排除商机；未记录阶段按完成算。 |
| KPI-FUNNEL-05 | 整体商机转化率 | OPP_WIN_RATE | 成交商机数占有效商机数的比例，漏斗整体效率指标。 | 成交商机数 ÷ 有效商机数 | 时间窗：同窗进入与成交；金额口径：不涉金额；主体范围：分母为有效商机数（A/B/C 未过期）。 | fact_opportunity.opp_id；fact_opportunity.opp_grade；fact_opportunity.opp_status | 月 | 06杨炒勺 | 整体转化率低于历史区间进黄色；转化下滑先分阶段定位，不归因个人。 | 分母含线索/D/E 级商机；把成交客户数当成交商机数。 |
| KPI-FUNNEL-06 | 阶段停滞天数 | STALL_DAYS | 商机在当前阶段无推进的天数，识别停滞与阻塞。 | 分析日 − 最近推进日（无推进记录取 stage_enter_date） | 时间窗：分析日写死；金额口径：不涉金额；主体范围：无推进记录取 stage_enter_date；政采类按公告节点判断（购标/投标/开标算推进）。 | fact_opportunity.last_advance_date；fact_opportunity.stage_enter_date；fact_opportunity.opp_id | 周 | 01杨炒面 | >14 天为停滞（黄色）；>21 天橙色；投标窗口 ≤5 天且关键材料缺失触发红色。 | 无推进记录仍按最近推进日算；把公告节点动作漏判为推进；分析日前后漂移。 |
| KPI-FUNNEL-07 | 停滞商机预算额 | STALL_BUDGET | 处于停滞状态商机的预算金额合计，BUDGET 口径，不计销售额。 | Σ stagnation 商机 budget_amt | 时间窗：分析日快照；金额口径：BUDGET（公告预算/最高限价），不计销售额；主体范围：停滞商机（>14 天）；单位元入库存数。 | fact_opportunity.budget_amt；fact_opportunity.opp_id；fact_opportunity.stage | 周 | 01杨炒面 | 停滞预算额规模越大优先级越高；预算口径冲突（万元/元/框架单价）先归一化再汇总。 | 把 BUDGET 计入销售额；框架单价/下浮率混入预算合计；未归一化单位直接相加。 |
| KPI-FUNNEL-08 | 成交周期中位数 | WIN_CYCLE_MED | 从首次接触到成交的周期中位数，用中位数不用均值防极端值。 | median(成交日 − 首次接触日) | 时间窗：已成交商机；金额口径：不涉金额；主体范围：自然日；样本不足须注明，不强行给结论。 | fact_opportunity.opp_id；fact_order.order_date；fact_opportunity.stage_enter_date | 季 | 06杨炒勺 | 成交周期拉长进黄色；长周期大单单独标注，不与常规周期混算。 | 用均值代替中位数；首次接触日取建档日；样本不足仍下结论。 |
| KPI-FUNNEL-09 | 预计成交价值 | EXP_WIN_VALUE | 停滞商机预算按阶段历史转化率加权的预计价值，BUDGET 口径并注明样本条数。 | Σ(停滞商机 budget_amt × 该阶段历史转化率) | 时间窗：分析日快照；金额口径：BUDGET 口径，不计销售额；主体范围：必须注明样本条数；转化率样本不足须标【待核实】。 | fact_opportunity.budget_amt；fact_opportunity.stage；fact_opportunity.opp_id | 周 | 06杨炒勺 | 预计价值仅供管道参考，不进实绩；转化率样本 <5 条时置信度标低。 | 把预计成交价值当销售额实绩；不注明样本条数；用 DEAL 口径金额做加权基数。 |
| KPI-FUNNEL-10 | 商机按期动作率 | OPP_ON_TIME_RATE | 截止前完成关键动作的商机占有效商机比例，衡量过程执行节奏。 | 截止前完成关键动作的商机数 ÷ 有效商机数 | 时间窗：同窗；金额口径：不涉金额；主体范围：政采按公告节点判定；分母为有效商机数。 | fact_follow_task.opp_id；fact_follow_task.due_date；fact_follow_task.exec_status；fact_opportunity.opp_id | 周 | 03杨炒饼 | 按期动作率偏低进黄色；关键动作逾期联动任务逾期率 KPI-ALERT-09。 | 节点判定口径与公告节点不一致；分母含过期/排除商机。 |
| KPI-FUNNEL-11 | 投标中标率 | BID_WIN_RATE | 参与投标商机中的中标比例，参与投标数不含弃标未投。 | 中标数 ÷ 参与投标数 | 时间窗：同窗；金额口径：不涉金额；主体范围：参与投标数不含弃标未投；流标/废标单列。 | fact_opportunity.opp_id；fact_opportunity.purchase_method；fact_order.opp_id | 季 | 03杨炒饼 | 中标率低于历史区间进黄色；连续未中标归因先列可验证因素，不归因个人能力。 | 把弃标未投标计入参与数；中标商机与订单未关联核对。 |

## 8.6 增长与流失域 GROW

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-GROW-01 | 复购客户数 | REPEAT_CUST_CNT | 上期与本期均有成交的客户数量，复购≠同单多次。 | COUNT(cust_id WHERE 上期与本期均有成交) | 时间窗：上期与本期等长；金额口径：不涉金额；主体范围：按 cust_id 去重，跨两期均有有效订单。 | fact_order.cust_id；fact_order.order_date；dim_customer.cust_id | 月 | 02杨炒粉 | 复购客户数环比下降进黄色；老客户流失联动 KPI-GROW-05。 | 把同单多次购买/同客户多 SKU 行算复购；两期窗口不等长。 |
| KPI-GROW-02 | 复购率 | REPEAT_RATE | 复购客户占上期成交客户的比例，分母是上期客户。 | 复购客户数 ÷ 上期成交客户数 | 时间窗：上期与本期等长；金额口径：不涉金额；主体范围：分母为上期成交客户数，不是本期。 | fact_order.cust_id；fact_order.order_date；dim_customer.cust_id | 月 | 06杨炒勺 | 复购率下滑进黄色；与客户留存率同源不同名，须二者统一口径。 | 分母误用本期成交客户数；与留存率口径不统一。 |
| KPI-GROW-03 | 客户留存率 | CUST_RETENTION | 上期成交客户在本期仍成交的比例，与复购率同源不同名。 | 本期与上期均有成交客户数 ÷ 上期成交客户数 | 时间窗：上期与本期等长；金额口径：不涉金额；主体范围：与 KPI-GROW-02 同源，须统一口径并并列说明。 | fact_order.cust_id；fact_order.order_date；dim_customer.cust_id | 月 | 06杨炒勺 | 留存率下降进黄色；留存与流失客户清单须能勾稽对上。 | 复购率与留存率各用一套分母；客户归并规则两期不一致。 |
| KPI-GROW-04 | 沉睡客户数 | DORMANT_CNT | 距上次采购超过 1.5 倍平均间隔且不少于 180 天的客户数量。 | COUNT(cust_id WHERE 距今 > 1.5×AVG_INTERVAL_DAYS 且 ≥180 天) | 时间窗：分析日快照；金额口径：不涉金额；主体范围：AVG_INTERVAL_DAYS 见 KPI-CUST-06；平均间隔样本不足时注明并按 180 天兜底判定。 | dim_customer.last_deal_date；dim_customer.avg_interval_days；dim_customer.cust_id | 周 | 02杨炒粉 | 沉睡客户标黄色，30 天内触达；沉睡转流失联动 KPI-GROW-05。 | 把无跟进记录当作客户沉睡；平均间隔样本不足仍机械套用倍数。 |
| KPI-GROW-05 | 流失客户数 | CHURN_CNT | 距上次采购超过 3 倍平均间隔且 ≥365 天，或连续 2 个采购周期未下单的客户数量。 | COUNT(cust_id WHERE 距今 > 3×AVG_INTERVAL_DAYS 且 ≥365 天；或连续 2 个采购周期未下单) | 时间窗：分析日快照；金额口径：不涉金额；主体范围：两条件为「或」；未记录联系记录不得当作流失证据。 | dim_customer.last_deal_date；dim_customer.avg_interval_days；dim_customer.cust_id | 月 | 02杨炒粉 | 流失触发红色，升级 00杨炒饭；流失客户须附风险等级与候选原因。 | 以「未记录联系」判流失；两条件误取「且」；年度集中采购型客户被误判流失。 |
| KPI-GROW-06 | 流失率 | CHURN_RATE | 流失客户占期初活跃客户的比例。 | 流失客户数 ÷ 期初活跃客户数 | 时间窗：期初=上一周期有成交客户数；金额口径：不涉金额；主体范围：与流失客户清单勾稽。 | dim_customer.cust_id；dim_customer.last_deal_date；fact_order.order_date | 月 | 06杨炒勺 | 流失率升高进橙色；单客户金额降 >50% 联动缩减率核查。 | 分母用期末存量客户；流失口径与 KPI-GROW-05 不一致。 |
| KPI-GROW-07 | 金额缩减率 | SHRINK_RATE | 客户本期金额相对上期的缩减幅度，仅本期 <上期 50% 且笔数未增计为缩减客户。 | (上期金额 − 本期金额) ÷ 上期金额 | 时间窗：上期与本期等长；金额口径：同一成交口径；主体范围：仅「本期 < 上期 50% 且笔数未增」计为缩减客户。 | fact_order.cust_id；fact_order.order_amt；fact_order.order_date | 月 | 06杨炒勺 | 缩减客户标橙色，查是否被切份额；金额突增 >300% 且非常规周期先标灰色核实录入。 | 笔数已增仍计缩减；上期金额为 0 强行相除；预算口径金额参与缩减比较。 |
| KPI-GROW-08 | 采购间隔倍数 | INTERVAL_RATIO | 本次间隔相对历史平均间隔的倍数，识别间隔拉长趋势。 | 本次间隔天数 ÷ AVG_INTERVAL_DAYS | 时间窗：本次采购与历史同期；金额口径：不涉金额；主体范围：AVG_INTERVAL_DAYS 见 KPI-CUST-06；样本不足注明。 | dim_customer.last_deal_date；dim_customer.avg_interval_days；fact_order.order_date | 月 | 02杨炒粉 | >1.5 倍列入观察（黄色）；间隔拉长与沉睡/流失判定联动。 | 平均间隔样本 <2 笔仍算倍数；把自然日与工作日混用。 |
| KPI-GROW-09 | 品类拓展率 | CAT_EXPAND_RATE | 本期新增品类的客户占上期成交客户比例，衡量横向拓展。 | 本期新增品类客户数 ÷ 上期成交客户数 | 时间窗：上期与本期等长；金额口径：不涉金额；主体范围：新增品类以 cat_id 判断。 | fact_order.cust_id；fact_order_line.cat_id；fact_order.order_date | 季 | 02杨炒粉 | 拓展率偏低进黄色；老客户增购/品类扩展机会进模块9 机会清单。 | 品类编码未归并导致误判新增；分母误用本期客户数。 |
| KPI-GROW-10 | 客户净增长 | NET_CUST_GROWTH | 新增客户减去流失客户的净额，须与客户数变动勾稽对上。 | NEW_CUST_CNT − CHURN_CNT | 时间窗：同窗；金额口径：不涉金额；主体范围：与 KPI-CUST-02、KPI-GROW-05 同口径；须与存量客户数变动勾稽。 | dim_customer.cust_id；dim_customer.first_deal_date；dim_customer.last_deal_date | 月 | 06杨炒勺 | 净增长为负且存量持续下降进橙色；勾稽差异 1 家即回查。 | 新增与流失口径不同窗；净增长与客户数变动对不上仍出结论。 |
| KPI-GROW-11 | 增长机会潜在价值 | OPP_POT_VALUE | GO- 编号机会逐条列示的潜在价值合计，仅允许两种估算法并标假设。 | Σ 机会潜在价值（GO- 编号逐条列示） | 时间窗：本期机会清单；金额口径：潜在价值（非成交），只允许两法：历史同类客户均值／历史额×保守比例（默认 15%，须标假设）；主体范围：逐条 GO-YYYYMMDD-NN 列示。 | fact_opportunity.opp_id；dim_customer.cust_id；fact_order.order_amt | 月 | 03杨炒饼 | 无依据的机会不写价值，只写「价值待核实」；估算样本条数与置信度必须注明。 | 自创第三种估值法；默认 15% 比例不标假设；把机会价值当预计收入。 |
| KPI-GROW-12 | 销售开发评价分 | DEV_SCORE | 由新开客户、跟进按期率、商机转化率加权的 0–100 结构描述分。 | 新开客户数标准化×0.4 + 跟进按期率×0.3 + 商机转化率×0.3 | 时间窗：同窗；金额口径：不涉金额；主体范围：按 sales_id；仅作结构描述，禁止归因个人能力。 | fact_sales_perf.sales_id；fact_follow_task.exec_status；fact_opportunity.opp_id | 季 | 06杨炒勺 | 得分异常背离须先列可验证行为差异与待核实项（客户资源分配、区域难度）。 | 把该分作为个人能力/考核排名；三项权重与基线不一致；标准化口径缺失仍打分。 |

## 8.7 预警域 ALERT

| KPI编号 | 中文名 | 英文代码 | 定义 | 计算公式 | 统计口径 | 来源字段 | 更新频率 | 责任岗位 | 异常阈值 | 常见误用 |
|---|---|---|---|---|---|---|---|---|---|---|
| KPI-ALERT-01 | 预警条数 | ALERT_CNT | 按四级（红/橙/黄/灰）统计的预警数量分布。 | COUNT(alert_id) GROUP BY level | 时间窗：分析周期；金额口径：不涉金额；主体范围：四级见基线第六节；每条预警必带编号、级别、触发数据、影响估计、责任岗位、建议动作、复核日期。 | fact_alert.alert_id；fact_alert.alert_level；fact_alert.triggered_at | 日 | 06杨炒勺 | 红色条数新增即进 24h 定责流程；灰色预警只补数不下结论。 | 预警级别自造阈值；预警缺触发数据/影响估计/责任岗位仍入账。 |
| KPI-ALERT-02 | 红色预警 24h 定责率 | RED_RESP_RATE | 红色预警中 24 小时内已定责到岗的比例。 | 24h 内已定责红色预警数 ÷ 红色预警数 | 时间窗：同窗触发的红色预警；金额口径：不涉金额；主体范围：定责须落到 01–05 具名岗位，不写含糊部门。 | fact_alert.alert_id；fact_alert.alert_level；fact_alert.owner_role；fact_alert.triggered_at；fact_alert.closed_at | 日 | 00杨炒饭 | 红色预警 24h 内未定值岗触发流程升级；定责岗位必须具名。 | 定责落到「销售部」等含糊指代；超时未定责仍计入已闭环。 |
| KPI-ALERT-03 | 预警时限内响应率 | ALERT_SLA_RATE | 各级预警在规定时限内响应的比例，时限按级别取第六节。 | 时限内响应条数 ÷ 预警总数 | 时间窗：同窗；金额口径：不涉金额；主体范围：时限按级别：红 24h／橙 3 个工作日／黄 本周内／灰 先补数。 | fact_alert.alert_id；fact_alert.alert_level；fact_alert.triggered_at；fact_alert.action_desc | 周 | 06杨炒勺 | SLA 达标率低于近期水平进黄色；超时预警逐条列责任岗位。 | 各级时限混用；未响应与已关闭混淆。 |
| KPI-ALERT-04 | 预警闭环率 | ALERT_CLOSE_RATE | 复核关闭预警占预警总数比例，关闭须有复核日与结论。 | 复核关闭条数 ÷ 预警总数 | 时间窗：同窗；金额口径：不涉金额；主体范围：关闭须有复核日（review_date）与结论，状态为已关闭。 | fact_alert.alert_id；fact_alert.alert_status；fact_alert.review_date；fact_alert.closed_at | 周 | 06杨炒勺 | 闭环率偏低进黄色；无复核日/结论的「关闭」不计闭环。 | 把处理中/保留观察计为闭环；关闭无复核记录。 |
| KPI-ALERT-05 | 平均处置时长 | ALERT_MTTR | 已关闭预警从触发到关闭的平均时长，未关闭不计入分母。 | Σ(关闭日 − 触发日) ÷ 已关闭条数 | 时间窗：已关闭预警；金额口径：不涉金额；主体范围：自然日；未关闭条数不计入分母。 | fact_alert.triggered_at；fact_alert.closed_at；fact_alert.alert_status | 月 | 06杨炒勺 | 处置时长超级别时限进黄色；长时长预警按级别归类复盘。 | 分母含未关闭预警；触发/关闭时间字段缺失仍算时长。 |
| KPI-ALERT-06 | 关键字段缺失率 | FIELD_MISS_RATE | 某字段空值记录占该表总记录比例，逐字段报，不报总平均。 | 某字段空值记录数 ÷ 该表总记录数 | 时间窗：分析日快照；金额口径：不涉金额；主体范围：逐字段、逐表计算；空值含空白/未披露/待核实占位。 | fact_data_quality.table_name；fact_data_quality.field_name；fact_data_quality.error_count | 周 | 05杨炒锅 | 关键字段（金额/日期/客户/订单号）缺失率升高触发灰色预警；逐字段列入质量台账。 | 报总平均缺失率掩盖关键字段；把合法「未披露」当空值却不区分口径。 |
| KPI-ALERT-07 | 数据异常记录率 | DQ_ERR_RATE | 异常记录占总记录比例，异常含解析失败/重复/越界。 | 异常记录数 ÷ 总记录数 | 时间窗：分析周期入库记录；金额口径：不涉金额；主体范围：异常含金额/日期解析失败、完全重复行、数值越界、日期越界。 | fact_data_quality.issue_id；fact_data_quality.issue_type；fact_data_quality.error_count | 周 | 05杨炒锅 | 异常率超质量阈值进灰色预警；解析失败行单列，不用替代值补齐。 | 异常记录清洗后才统计导致漏报；重复行未去重计入总量。 |
| KPI-ALERT-08 | 口径冲突未闭环数 | CONFLICT_OPEN_CNT | 问题类型为「口径混用」且未闭环的 ISS 记录数量。 | COUNT(ISS WHERE 问题类型='口径混用' 且 状态≠已闭环) | 时间窗：分析日快照；金额口径：不涉金额；主体范围：关联 ISS- 编号；冲突不做取舍、不取平均。 | fact_data_quality.issue_id；fact_data_quality.issue_type；fact_data_quality.issue_status | 周 | 06杨炒勺 | 存在未闭环口径冲突时，相关指标标灰色、不下结论；闭环须留裁决记录。 | 冲突两表取平均/择一入账；口径冲突未登记 ISS 直接出报告。 |
| KPI-ALERT-09 | 跟进任务逾期率 | TASK_OVERDUE_RATE | 在办任务中逾期未完成的比例。 | 逾期未完成任务数 ÷ 在办任务数 | 时间窗：分析日快照；金额口径：不涉金额；主体范围：在办=未开始+进行中；已完成/已搁置/已取消不计分母。 | fact_follow_task.task_id；fact_follow_task.due_date；fact_follow_task.exec_status | 周 | 03杨炒饼 | 逾期率升高进黄色；关键商机任务逾期联动橙色/红色阻塞核查。 | 分母含已取消/已搁置任务；逾期判定未对照分析日。 |
| KPI-ALERT-10 | 异常波动指标数 | ABNORMAL_KPI_CNT | 偏离近 6 期均值 ±25% 的指标数量，与 KPI-PERF-12 配套。 | COUNT(KPI WHERE 偏离近 6 期均值 ±25%) | 时间窗：近 6 期；金额口径：随各指标口径；主体范围：纳入监控的经营指标清单；样本不足 6 期的指标不参与计数。 | fact_sales_perf.actual_amt；fact_alert.rule_id | 月 | 06杨炒勺 | 异常指标逐条挂成因候选与级别；±25% 阈值与 KPI-PERF-12 一致。 | 样本不足 6 期仍计异常；跨口径指标一起比较偏离度。 |

## 三、指标使用规则

### 3.1 唯一真源

- 本字典（含配套 CSV/XLSX）是 78 项指标编号、中文名、英文代码、公式、口径要点的唯一真源；其他交付物引用指标时只写「KPI-XXX-NN 中文名」，公式不重写、不改写。
- 基线第八节冻结期间，编号不得新增、不得删除、不得重排；域内编号连续。

### 3.2 跨文件引用规则

- 跨文件、跨岗位引用指标一律使用 KPI 编号 + 中文名（如「KPI-PERF-01 销售额」），不得在其他文件中另立简称或别名。
- 引用阈值、枚举、分层判定时，指向基线第三/五/六节与本字典对应指标行，不得复制一份口径在别处改写。

### 3.3 变更批准流程

1. 新增指标：提出岗位在交付物「拟增指标」段落登记（编号建议 `KPI-<域>-NN`、英文名、公式、口径、阈值、来源字段、理由），报 00杨炒饭 批准后由 06杨炒勺 补号入库，05杨炒锅 落表。
2. 修改公式/阈值/口径：由 06杨炒勺 起草变更说明（原口径、新口径、影响指标、兼容处理），00杨炒饭 批准；变更记录写入 XLSX「版本与变更记录」sheet。
3. 废弃指标：先标记 `废弃` 并保留编号与历史版本，不得直接删行；废弃满一个复盘周期且无引用后，由 05杨炒锅 归档。

### 3.4 历史采购记录使用边界

- `fact_hist_purchase`（TBL-HIST）只服务客户画像、采购周期节奏观察与增长机会识别；**不参与 KPI-PERF-01 销售额等任何销售额类指标计算**，不得据此计算复购/留存/流失等成交口径指标。
- 真实订单接入前，历史公开采购记录仅可作代理演示，结果必须标注「代理演示·非我方成交口径」，不得与 fact_order 订单口径混算、互比、合并入同一指标序列。

### 3.5 口径冲突登记

- 两表/两岗位数字冲突时，不做取舍、不取平均，按 `ISS-` 编号登记到 fact_data_quality（问题类型='口径混用'），关联 KPI 编号与双方数值、差异、缺哪份材料、找哪个岗位。
- 冲突未闭环前，相关指标在报告中标灰色（数据不足），不下结论；闭环须留裁决记录（裁决人、口径、生效时间）。
- 本轮已登记待核实差异（基线 2.1 节，【待核实】）：①任务书预算合计 1,323.22 万元 vs 复算 1,381.99 万元（21 条可解析），差 58.77 万元；②T01 商机台账 32 条 vs 主台账 28 条，差 4 条；③同一商机预算文本格式不一，需归一化后入库。

## 四、与既有资产/既有台账的衔接（字段、编号、路径）

| 既有资产 | 绝对路径 | 与本字典的衔接 |
|---|---|---|
| 商机台账（T01） | `D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx` | 商机字段口径来源，对应 fact_opportunity；预算为 BUDGET 口径，不计销售额。 |
| 商机核验表（T02） | `D:\makeleagreatagain\03_业务数据\商机档案\商机核验表_广东T02_20261127.xlsx` | 核验状态、证据链字段来源，对应 fact_opportunity.verify_status／evidence_level。 |
| 主台账汇总 | `D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx` | 编号与字段主基准；商机 28 行×26 列、客户 2 行、跟进任务 12 条、数据质量 18 条、历史采购 27 条。 |
| 字段与编号规则 | `D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\F_数据字段说明及编号规则.md` | CUST-/OP-/TASK-/ISS- 前缀、三态标记、去重键；指标 KPI- 前缀沿用基线第七节。 |
| 06 岗位技能包 | `...\.user_skills\06_销售经营分析与复盘\`（SKILL.md、references\analysis-modules.md、references\output-standard.md） | 十模块阈值与常见误用为本字典「异常阈值」「常见误用」列的底层依据，不推翻。 |

## 五、边界、假设与待核实事项

- 【待核实】真实销售订单 0 条（基线 2.1 节）：凡依赖 fact_order／fact_order_line／fact_sales_perf 成交数据的指标，本轮状态为「数据未接入」，不得出实绩值。
- 【待核实】fact_opportunity／fact_follow_task／fact_alert／fact_data_quality 物理表尚未入库；现有台账为 Excel/CSV 过渡形态，字段映射待 G 交付物落地。
- 【待核实】基线 2.1 节三项差异（见 3.4）在闭环前，相关金额类指标只做结构登记，不做汇总结论。
- 无成本/供货价数据时只谈销售额与结构，禁止推算毛利、利润率（基线第三节铁律 3）。
- 历史采购明细表 27 条为公开历史采购记录，不等同我方成交订单，不得据此计算复购/留存/流失。

## 六、验收自查（对照本次验收标准逐条打勾）

1. ✅ 指标全覆盖：78 项（PERF 12／CUST 12／ORD 10／SKU 11／FUNNEL 11／GROW 12／ALERT 10），七域均 ≥6。
2. ✅ 每指标 11 列齐全；公式可代入、分母写明；来源字段写到 `表.字段`。
3. ✅ 跨文件引用只写 KPI 编号；公式与基线第八节逐字一致，未改写、未增删编号。
4. ✅ 未授权数据源（京东后台/军网/G采通/BI）未取数；不可计算指标在 CSV/XLSX 映射列如实标注。
5. ✅ 无虚构销售数据；出现的真实数字均带基线 2.1 节文件名口径，其余标「待接入／示例」。
6. ✅ 阈值、枚举、分层、预警级别与基线第三/五/六/九节一致。
7. ✅ 边界与待核实段落在位，责任岗位具名到 00–06。
