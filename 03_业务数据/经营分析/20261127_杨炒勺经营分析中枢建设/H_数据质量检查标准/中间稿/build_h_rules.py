# -*- coding: utf-8 -*-
"""生成 H_质检规则清单_20261127.csv。
列：规则ID｜对象表.字段｜判定规则（可执行 Python 表达式）｜严重级别｜处理动作｜责任岗位｜巡检频率
表达式中行记录以字典 f 访问；枚举组取自 G_字段命名与枚举规范；父表主键集合由脚本加载。
"""
import csv, os

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设"
H_DIR = os.path.join(ROOT, "H_数据质量检查标准")
os.makedirs(os.path.join(H_DIR, "中间稿"), exist_ok=True)

HEAD = ["规则ID", "对象表.字段", "判定规则（可执行表达式）", "严重级别", "处理动作", "责任岗位", "巡检频率"]

R = []
def add(rid, obj, expr, sev, action, owner, freq):
    R.append([rid, obj, expr, sev, action, owner, freq])

# ============ 一、完整性 QC-CMP ============
add("QC-CMP-01", "dim_customer.cust_id", 'f["cust_id"] is None or str(f["cust_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-02", "dim_customer.cust_name", 'f["cust_name"] is None or str(f["cust_name"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-03", "dim_customer.cust_status", 'f["cust_status"] is None or str(f["cust_status"]).strip()==""', "严重", "退回补录", "05杨炒锅", "日检")
add("QC-CMP-04", "fact_order.order_id", 'f["order_id"] is None or str(f["order_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-05", "fact_order.cust_id", 'f["cust_id"] is None or str(f["cust_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-06", "fact_order.order_date", 'f["order_date"] is None or str(f["order_date"]).strip()==""', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-CMP-07", "fact_order.order_amt", 'f["order_amt"] is None or str(f["order_amt"]).strip()==""', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-CMP-08", "fact_order_line.line_id", 'f["line_id"] is None or str(f["line_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-09", "fact_order_line.order_id", 'f["order_id"] is None or str(f["order_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-10", "fact_order_line.sku_id", 'f["sku_id"] is None or str(f["sku_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-11", "dim_sku.sku_id", 'f["sku_id"] is None or str(f["sku_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-12", "dim_sku.sku_name", 'f["sku_name"] is None or str(f["sku_name"]).strip()==""', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-CMP-13", "fact_sales_perf.perf_id", 'f["perf_id"] is None or str(f["perf_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-14", "fact_sales_perf.sales_id", 'f["sales_id"] is None or str(f["sales_id"]).strip()==""', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-CMP-15", "fact_opportunity.opp_id", 'f["opp_id"] is None or str(f["opp_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-16", "fact_opportunity.opp_name", 'f["opp_name"] is None or str(f["opp_name"]).strip()==""', "严重", "退回补录", "01杨炒面", "入库前检")
add("QC-CMP-17", "fact_opportunity.source_channel", 'f["source_channel"] is None or str(f["source_channel"]).strip()==""', "一般", "留痕放行", "01杨炒面", "日检")
add("QC-CMP-18", "fact_follow_task.task_id", 'f["task_id"] is None or str(f["task_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-19", "fact_follow_task.task_content", 'f["task_content"] is None or str(f["task_content"]).strip()==""', "严重", "退回补录", "03杨炒饼", "入库前检")
add("QC-CMP-20", "fact_alert.alert_id", 'f["alert_id"] is None or str(f["alert_id"]).strip()==""', "致命", "阻断入库", "06杨炒勺", "入库前检")
add("QC-CMP-21", "fact_data_quality.issue_id", 'f["issue_id"] is None or str(f["issue_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-22", "fact_hist_purchase.hist_id", 'f["hist_id"] is None or str(f["hist_id"]).strip()==""', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CMP-23", "fact_hist_purchase.cust_id", 'f["cust_id"] is None or str(f["cust_id"]).strip()==""', "严重", "退回补录", "02杨炒粉", "入库前检")

# ============ 二、唯一性 QC-UNI ============
add("QC-UNI-01", "dim_customer.cust_id", 'GROUP BY cust_id HAVING COUNT(*)>1', "致命", "阻断入库", "05杨炒锅", "日检")
add("QC-UNI-02", "dim_customer.cust_name", 'GROUP BY cust_name HAVING COUNT(*)>1（归并前旧称须在归并说明登记）', "严重", "退回补录", "02杨炒粉", "周检")
add("QC-UNI-03", "fact_order.order_id", 'GROUP BY order_id HAVING COUNT(*)>1；业务键 order_no_platform 同查', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-UNI-04", "fact_order_line.line_id", 'GROUP BY line_id HAVING COUNT(*)>1', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-UNI-05", "dim_sku.sku_id", 'GROUP BY sku_id HAVING COUNT(*)>1；sku_code_jd/sku_code_jw 非空值不得重复', "严重", "退回补录", "05杨炒锅", "周检")
add("QC-UNI-06", "fact_sales_perf.perf_id", '主键 perf_id 唯一；业务键 GROUP BY period_type,period_start,sales_id,platform_channel HAVING COUNT(*)>1', "严重", "退回补录", "06杨炒勺", "周检")
add("QC-UNI-07", "fact_opportunity.opp_id", 'GROUP BY opp_id HAVING COUNT(*)>1', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-UNI-08", "fact_opportunity.cust_name_raw+opp_name+notice_date/source_url", '业务键 GROUP BY cust_name_raw,opp_name,COALESCE(notice_date,source_url) HAVING COUNT(*)>1', "严重", "退回补录", "01杨炒面", "日检")
add("QC-UNI-09", "fact_follow_task.task_id", 'GROUP BY task_id HAVING COUNT(*)>1', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-UNI-10", "fact_alert.alert_id", 'GROUP BY alert_id HAVING COUNT(*)>1；同 object_type+object_id+rule_id 未关闭不重复触发', "一般", "留痕放行", "06杨炒勺", "日检")
add("QC-UNI-11", "fact_data_quality.issue_id", 'GROUP BY issue_id HAVING COUNT(*)>1；同 table_name+field_name+rule_id 未闭环不重复登记', "一般", "留痕放行", "05杨炒锅", "日检")
add("QC-UNI-12", "fact_hist_purchase.hist_id", '主键 hist_id 唯一；业务键 GROUP BY cust_id,project_name,purchase_time_text,amt_kind_tag HAVING COUNT(*)>1', "严重", "退回补录", "05杨炒锅", "周检")

# ============ 三、一致性 QC-CON ============
add("QC-CON-01", "fact_order.cust_id", 'f["cust_id"]!="" AND f["cust_id"] NOT IN PARENT_KEYS["dim_customer.cust_id"]', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CON-02", "fact_order_line.order_id", 'f["order_id"]!="" AND f["order_id"] NOT IN PARENT_KEYS["fact_order.order_id"]', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-CON-03", "fact_order_line.sku_id", 'f["sku_id"]!="" AND f["sku_id"] NOT IN PARENT_KEYS["dim_sku.sku_id"]', "致命", "阻断入库", "04杨炒蛋", "入库前检")
add("QC-CON-04", "fact_opportunity.cust_id", 'f["cust_id"]!="" AND f["cust_id"] NOT IN PARENT_KEYS["dim_customer.cust_id"]', "严重", "退回补录", "02杨炒粉", "日检")
add("QC-CON-05", "fact_follow_task.opp_id", 'f["opp_id"]!="" AND NOT all(x IN PARENT_KEYS["fact_opportunity.opp_id"] for x in split_multi(f["opp_id"]))', "严重", "退回补录", "03杨炒饼", "日检")
add("QC-CON-06", "fact_follow_task.cust_id", 'f["cust_id"]!="" AND NOT all(x IN PARENT_KEYS["dim_customer.cust_id"] for x in split_multi(f["cust_id"]))', "严重", "退回补录", "03杨炒饼", "日检")
add("QC-CON-07", "fact_hist_purchase.cust_id", 'f["cust_id"]!="" AND f["cust_id"] NOT IN PARENT_KEYS["dim_customer.cust_id"]', "致命", "阻断入库", "02杨炒粉", "入库前检")
add("QC-CON-08", "fact_order_line.line_amt", 'abs(num(f["line_amt"]) - round(num(f["qty"])*num(f["unit_price"]),2)) > 0.01', "严重", "退回补录", "04杨炒蛋", "入库前检")
add("QC-CON-09", "fact_order.order_amt", 'abs(num(f["order_amt"]) - SUM(line_amt WHERE order_id=f["order_id"])) > 0.01', "严重", "退回补录", "05杨炒锅", "日检")
add("QC-CON-10", "fact_order.cancel_reason / fact_follow_task.task_result / fail_reason", '状态条件勾稽：deliver_status=已取消 时 cancel_reason 必填；exec_status=已完成 时 task_result 必填；exec_status∉(已完成,已取消,已搁置) 时 fail_reason 必填', "一般", "留痕放行", "03杨炒饼", "日检")
add("QC-CON-11", "fact_alert.object_id", '按 object_type 取值：customer→dim_customer.cust_id；order→fact_order.order_id；opportunity→fact_opportunity.opp_id；task→fact_follow_task.task_id；sku→dim_sku.sku_id；object_id 非空且须在对应父键集合中', "严重", "退回补录", "06杨炒勺", "日检")
add("QC-CON-12", "fact_data_quality.issue_id", 'sample_desc/对象编号可回溯到 table_name 指定表中的记录；回溯不到标【待核实】并保留 ISS 编号', "一般", "留痕放行", "05杨炒锅", "周检")
add("QC-CON-13", "fact_opportunity（T01 vs 主台账条数勾稽）", 'COUNT(T01 商机台账) - COUNT(主台账 商机主台账) <> 0，差值逐条出对照清单', "一般", "留痕放行", "05杨炒锅", "周检")
add("QC-CON-14", "跨表/跨行日期逻辑", 'sign_date≥order_date；ar_paid_date≥order_date；last_deal_date≥first_deal_date；closed_at≥created_at；closed_at≥triggered_at；review_date≥triggered_at；period_end≥period_start；last_advance_date≤updated_at', "严重", "退回补录", "05杨炒锅", "日检")

# ============ 四、有效性 QC-VAL ============
add("QC-VAL-01", "fact_order.platform_channel", 'str(f["platform_channel"]) not in ENUM["channel"]', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-VAL-02", "fact_order.amt_kind", 'str(f["amt_kind"]) not in ENUM["amt_kind"]', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-VAL-03", "fact_order.deliver_status", 'str(f["deliver_status"]) not in ENUM["deliver_status"] OR str(f["return_flag"]) not in ("Y","N")', "严重", "退回补录", "04杨炒蛋", "入库前检")
add("QC-VAL-04", "数值金额/数量字段", 'num(f[field]) < 0（order_amt/tax_amt/unit_price/line_amt/discount_rate/qty/pkg_qty/credit_days/error_count/avg_interval_days/cat_cnt/target_amt/actual_amt 等任一可解析数值为负）', "致命", "阻断入库", "05杨炒锅", "入库前检")
add("QC-VAL-05", "日期字段", '日期不可解析或晚于基准日 2026-11-27 之后超合理范围；格式须 YYYY-MM-DD 或 YYYY-MM-DD HH:MM:SS', "严重", "退回补录", "05杨炒锅", "日检")
add("QC-VAL-06", "dim_customer.cust_status", 'str(f["cust_status"]) not in ENUM["cust_status"]；merge_flag 须为 Y/N；sku_status 须在 sku_status 枚举', "严重", "退回补录", "05杨炒锅", "日检")
add("QC-VAL-07", "dim_customer.cust_tier / 评分", 'cust_tier not in ("A","B","C","D")；m_score/f_score/r_score 不在 0–3；cfr_score 不在 0–9 且不等于 m+f+r', "严重", "退回补录", "06杨炒勺", "周检")
add("QC-VAL-08", "fact_opportunity.opp_grade", 'str(f["opp_grade"]) not in ("A","B","C","D","E")', "一般", "留痕放行", "01杨炒面", "日检")
add("QC-VAL-09", "fact_opportunity.opp_status", 'str(f["opp_status"]) not in ENUM["opp_status"]', "严重", "退回补录", "01杨炒面", "日检")
add("QC-VAL-10", "fact_follow_task.exec_status", 'str(f["exec_status"]) not in ENUM["exec_status"]；alert_status/issue_status 不在对应枚举', "严重", "退回补录", "05杨炒锅", "日检")
add("QC-VAL-11", "fact_alert.alert_level", 'str(f["alert_level"]) not in ENUM["alert_level"]', "严重", "退回补录", "06杨炒勺", "日检")
add("QC-VAL-12", "evidence_level / owner_role / verify_status", 'evidence_level not in ("A","B","待核实")；owner_role not in ENUM["owner_role"]；verify_status not in ENUM["verify_status"]', "一般", "留痕放行", "05杨炒锅", "日检")
add("QC-VAL-13", "金额数值列", '金额数值列含单位字符串（万元/元/个/套等）或无法解析为数值；归一化前原文只允许留在 *_text/amt_text/ODS', "严重", "退回补录", "05杨炒锅", "入库前检")
add("QC-VAL-14", "fact_order_line.qty / unit", 'qty 可解析且 >0；unit 非空；与 dim_sku.unit 不一致记异常', "严重", "退回补录", "04杨炒蛋", "入库前检")
add("QC-VAL-15", "dim_sku.supply_price / price_ceiling", 'supply_price 与 price_ceiling 均可解析时 supply_price > price_ceiling', "严重", "退回补录", "04杨炒蛋", "周检")
add("QC-VAL-16", "fact_hist_purchase.amt_kind_tag", '历史表记录被计入 fact_order 销售额（跨表勾稽：hist_id 不得出现在订单行/订单头）；FRAME_UNIT/DISCOUNT/BUDGET 口径不得乘数量冒充合同额', "致命", "阻断入库", "06杨炒勺", "周检")
add("QC-VAL-17", "source_url", 'source_url 非空且不以 http:// 或 https:// 开头，且未标注「未披露（列表摘要）」', "一般", "留痕放行", "01杨炒面", "日检")
add("QC-VAL-18", "归类/方式/优先级/阶段/品类/周期/问题类型/级别/对象类型", 'cust_type/purchase_method/task_priority/stage/cat_name/period_type/issue_type/severity/object_type 不在对应枚举组取值范围内', "一般", "留痕放行", "05杨炒锅", "日检")

# ============ 五、及时性 QC-TIM ============
add("QC-TIM-01", "fact_follow_task.due_date", 'parse_date(due_date) < BASE_DATE AND exec_status NOT IN ("已完成","已取消","已搁置")', "严重", "退回补录", "03杨炒饼", "日检")
add("QC-TIM-02", "fact_opportunity.deadline", 'parse_date(deadline) < BASE_DATE AND opp_status NOT IN ("过期存档","排除")', "严重", "留痕放行", "01杨炒面", "日检")
add("QC-TIM-03", "updated_at", '在办记录 updated_at 距 BASE_DATE > 7 天仍未更新（在办=状态未关闭/未完成/有效）', "提示", "仅提示", "05杨炒锅", "周检")
add("QC-TIM-04", "fact_opportunity.last_advance_date", 'last_advance_date 可解析且晚于 updated_at', "一般", "留痕放行", "03杨炒饼", "周检")
add("QC-TIM-05", "fact_alert.review_date / closed_at", 'review_date/closed_at 可解析且早于 triggered_at', "严重", "退回补录", "06杨炒勺", "日检")
add("QC-TIM-06", "入库时效", '公告日期/上游日期到入库 updated_at 间隔 > 3 天', "提示", "仅提示", "05杨炒锅", "日检")

out = os.path.join(H_DIR, "H_质检规则清单_20261127.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEAD)
    w.writerows(R)
print("saved:", out, "rules:", len(R))
from collections import Counter
print(Counter(r[0].split("-")[1] for r in R))
