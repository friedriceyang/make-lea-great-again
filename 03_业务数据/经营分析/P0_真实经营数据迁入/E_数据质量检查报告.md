# E_数据质量检查报告（P0 迁入质检）

- 基准日：2026-11-28；质检脚本：`02_底稿与脚本\qc_p0.py`；规则基线：H_质检规则清单 73 条（CMP 23 / UNI 12 / CON 14 / VAL 18 / TIM 6）
- 质检对象：`01_迁入数据表\` 10 张基线表；未授权空表只做表头完整性核验，不产生记录级判定。

## 一、汇总统计

| 指标 | 计数 | 口径 |
|---|---:|---|
| 质检规则总数 | 73 | 按基线 H 清单逐条执行 |
| 异常清单条目（F） | 96 | 含上游台账登记问题与本轮 QC 巡检命中 |
| 致命 | 0 | 本轮无致命命中 |
| 严重 | 7 | 渠道待核 6、TIM-02 过期窗口 1 |
| 一般 | 49 | 枚举外取值、关联悬空、口径混用等 |
| 提示 | 40 | 留痕观察、待映射、待补证据 |
| 重复记录 | 0 | QC-UNI 域主键/业务键无重复命中 |
| 缺失/待补字段 | 38 | 含预算不可归一、岗位待派单等合规留空项，逐条见 F 清单 |
| 无法映射字段 | 11 | 见 D 映射表「待映射」行 |
| 来源不明/链接未披露 | 6 | 商机公告链接未披露（列表摘要），已标 verify_status 留痕 |
| 待核证据（evidence_level=待核实） | 24 | 商机摘要定级待复核，未转结论 |
| 本轮新检登记 DQ 问题 | 56 | 追加 ISS-019 起；提示级留 F 清单不重复入 DQ |

### 按规则域

| 域 | 规则数 | 命中规则数 | 命中条数 | 说明 |
|---|---:|---:|---:|---|
| CMP 完整性 | 23 | 0 | 0 | 已填表必填字段无缺失；空表规则不适用 |
| UNI 唯一性 | 12 | 0 | 0 | 主键/业务键无重复 |
| CON 一致性 | 14 | 2 | 27 | 26 条未建档商机关联悬空（合规留空）+ T01 条数勾稽差 4 |
| VAL 有效性 | 18 | 4 | 68 | 枚举外取值、渠道/岗位待核、口径留痕 |
| TIM 及时性 | 6 | 1 | 1 | 1 条在跟商机窗口已过（ISS-002 保留观察） |

## 二、问题类型分布

| 问题类型 | 条数 |
|---|---:|
| 缺失字段 | 38 |
| 口径混用 | 30 |
| 关联悬空 | 26 |
| 截止时间异常 | 1 |
| 真实性风险 | 1 |

## 三、逐规则结果

| 规则ID | 对象表.字段 | 严重级别 | 结果 | 命中条数 | 处理动作 |
|---|---|---|---|---:|---|
| QC-CMP-01 | dim_customer.cust_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-02 | dim_customer.cust_name | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-03 | dim_customer.cust_status | 严重 | 通过 | 0 | 退回补录 |
| QC-CMP-04 | fact_order.order_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-05 | fact_order.cust_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-06 | fact_order.order_date | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CMP-07 | fact_order.order_amt | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CMP-08 | fact_order_line.line_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-09 | fact_order_line.order_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-10 | fact_order_line.sku_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-11 | dim_sku.sku_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-12 | dim_sku.sku_name | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CMP-13 | fact_sales_perf.perf_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-14 | fact_sales_perf.sales_id | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CMP-15 | fact_opportunity.opp_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-16 | fact_opportunity.opp_name | 严重 | 通过 | 0 | 退回补录 |
| QC-CMP-17 | fact_opportunity.source_channel | 一般 | 通过 | 0 | 留痕放行 |
| QC-CMP-18 | fact_follow_task.task_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-19 | fact_follow_task.task_content | 严重 | 通过 | 0 | 退回补录 |
| QC-CMP-20 | fact_alert.alert_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CMP-21 | fact_data_quality.issue_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-22 | fact_hist_purchase.hist_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CMP-23 | fact_hist_purchase.cust_id | 严重 | 通过 | 0 | 退回补录 |
| QC-UNI-01 | dim_customer.cust_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-UNI-02 | dim_customer.cust_name | 严重 | 通过 | 0 | 退回补录 |
| QC-UNI-03 | fact_order.order_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-UNI-04 | fact_order_line.line_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-UNI-05 | dim_sku.sku_id | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-UNI-06 | fact_sales_perf.perf_id | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-UNI-07 | fact_opportunity.opp_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-UNI-08 | fact_opportunity.cust_name_raw+opp_name+notice_date/source_url | 严重 | 通过 | 0 | 退回补录 |
| QC-UNI-09 | fact_follow_task.task_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-UNI-10 | fact_alert.alert_id | 一般 | 空表不适用 | 0 | 留痕放行 |
| QC-UNI-11 | fact_data_quality.issue_id | 一般 | 通过 | 0 | 留痕放行 |
| QC-UNI-12 | fact_hist_purchase.hist_id | 严重 | 通过 | 0 | 退回补录 |
| QC-CON-01 | fact_order.cust_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CON-02 | fact_order_line.order_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CON-03 | fact_order_line.sku_id | 致命 | 空表不适用 | 0 | 阻断入库 |
| QC-CON-04 | fact_opportunity.cust_id | 严重 | 待核/提示 | 26 | 退回补录 |
| QC-CON-05 | fact_follow_task.opp_id | 严重 | 通过 | 0 | 退回补录 |
| QC-CON-06 | fact_follow_task.cust_id | 严重 | 通过 | 0 | 退回补录 |
| QC-CON-07 | fact_hist_purchase.cust_id | 致命 | 通过 | 0 | 阻断入库 |
| QC-CON-08 | fact_order_line.line_amt | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CON-09 | fact_order.order_amt | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CON-10 | fact_order.cancel_reason / fact_follow_task.task_result / fail_reason | 一般 | 空表不适用 | 0 | 留痕放行 |
| QC-CON-11 | fact_alert.object_id | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-CON-12 | fact_data_quality.issue_id | 一般 | 通过 | 0 | 留痕放行 |
| QC-CON-13 | fact_opportunity（T01 vs 主台账条数勾稽） | 一般 | 待核/提示 | 1 | 留痕放行 |
| QC-CON-14 | 跨表/跨行日期逻辑 | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-01 | fact_order.platform_channel | 严重 | 异常 | 9 | 退回补录 |
| QC-VAL-02 | fact_order.amt_kind | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-VAL-03 | fact_order.deliver_status | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-VAL-04 | 数值金额/数量字段 | 致命 | 通过 | 0 | 阻断入库 |
| QC-VAL-05 | 日期字段 | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-06 | dim_customer.cust_status | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-07 | dim_customer.cust_tier / 评分 | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-08 | fact_opportunity.opp_grade | 一般 | 通过 | 0 | 留痕放行 |
| QC-VAL-09 | fact_opportunity.opp_status | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-10 | fact_follow_task.exec_status | 严重 | 通过 | 0 | 退回补录 |
| QC-VAL-11 | fact_alert.alert_level | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-VAL-12 | evidence_level / owner_role / verify_status | 一般 | 待核/提示 | 20 | 留痕放行 |
| QC-VAL-13 | 金额数值列 | 严重 | 待核/提示 | 29 | 退回补录 |
| QC-VAL-14 | fact_order_line.qty / unit | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-VAL-15 | dim_sku.supply_price / price_ceiling | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-VAL-16 | fact_hist_purchase.amt_kind_tag | 致命 | 通过 | 0 | 阻断入库 |
| QC-VAL-17 | source_url | 一般 | 通过 | 0 | 留痕放行 |
| QC-VAL-18 | 归类/方式/优先级/阶段/品类/周期/问题类型/级别/对象类型 | 一般 | 待核/提示 | 10 | 留痕放行 |
| QC-TIM-01 | fact_follow_task.due_date | 严重 | 通过 | 0 | 退回补录 |
| QC-TIM-02 | fact_opportunity.deadline | 严重 | 异常 | 1 | 留痕放行 |
| QC-TIM-03 | updated_at | 提示 | 通过 | 0 | 仅提示 |
| QC-TIM-04 | fact_opportunity.last_advance_date | 一般 | 通过 | 0 | 留痕放行 |
| QC-TIM-05 | fact_alert.review_date / closed_at | 严重 | 空表不适用 | 0 | 退回补录 |
| QC-TIM-06 | 入库时效 | 提示 | 通过 | 0 | 仅提示 |

## 四、主要问题与修复建议

1. **关联悬空 26 条（QC-CON-04，一般）**：28 条商机中仅 OP-001/002 已挂 CUST-001/002，其余 26 条为未建档线索，cust_id 合规留空；由 02杨炒粉归并核验后回填，禁止按名称相似度伪造关联。
2. **采购方式枚举外取值 8 条（QC-VAL-18，一般）**：询价/比选/招标/比价/竞价等原文留痕，待基线枚举扩充或人工归并后回填；原始文本未改写。
3. **渠道待核 6 条（QC-VAL-01，严重）**：检索列表条目无法判定渠道枚举，source_channel 标「待核实」；补到公告详情后归并 GOV/ENT/DIRECT。
4. **责任岗位未派单（QC-VAL-12，提示）**：在跟商机 raw 为「待00杨炒饭派单」，存档商机 raw 为处置备注；00杨炒饭派单后回填七岗枚举。
5. **过期窗口 1 条（QC-TIM-02，严重）**：OP-20261127-009 征集窗口 2026-10-22 至 11-12 已过，状态为「有效-潜在观察」；沿用基线 ISS-002 保留观察，待 00 拍板移入过期存档或背景留存，质检侧不改级。
6. **预算/金额不可归一 29 条（QC-VAL-13，提示）**：未披露/待核实/框架单价/下浮率口径留空，未填 0、未估算；补录公告详情后回填。
7. **T01 条数勾稽差 4（QC-CON-13，一般）**：T01 32 条 vs 主台账 28 条，待 05 出逐条对照清单；预算合计差异 58.77 万元未裁决前只登记不取舍。

## 五、空表规则适用性说明

fact_order / fact_order_line / dim_sku / fact_sales_perf / fact_alert 本轮为空表：对应 CMP/UNI/CON/VAL/TIM 记录级规则标注「空表不适用」，不计通过也不计异常；表头与基线字段完整保留，待授权接入后按同一套规则复检。
