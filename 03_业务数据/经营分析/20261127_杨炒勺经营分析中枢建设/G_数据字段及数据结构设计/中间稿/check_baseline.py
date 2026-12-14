# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schema_def import TABLES

BASELINE = {
 "dim_customer": ["cust_id","cust_name","cust_short_name","cust_type","province","city","parent_cust_id","merge_flag","owner_sales_id","first_deal_date","last_deal_date","avg_interval_days","cat_cnt","m_score","f_score","r_score","cfr_score","cust_tier","tier_tags","cust_status","credit_days","data_source","evidence_level","updated_at"],
 "fact_order": ["order_id","order_no_platform","platform_channel","cust_id","order_date","promise_days","sign_date","order_amt","amt_kind","tax_amt","deliver_status","cancel_reason","return_flag","ar_due_date","ar_paid_date","sales_id","opp_id","project_no","data_source","evidence_level","updated_at"],
 "fact_order_line": ["line_id","order_id","sku_id","qty","unit","unit_price","line_amt","discount_rate","cat_id","batch_no","updated_at"],
 "dim_sku": ["sku_id","sku_code_jd","sku_code_jw","sku_name","brand","cat_id","cat_name","spec","unit","pkg_qty","supply_price","price_ceiling","channel_scope","sku_status","updated_at"],
 "fact_sales_perf": ["perf_id","period_type","period_start","period_end","sales_id","platform_channel","target_amt","actual_amt","amt_kind","order_cnt","cust_cnt","tgt_ach_rate","gap_amt","data_source","updated_at"],
 "fact_opportunity": ["opp_id","opp_name","cust_id","cust_name_raw","region","source_channel","source_url","notice_date","deadline","budget_amt","cat_id","opp_grade","opp_status","purchase_method","stage","stage_enter_date","last_advance_date","owner_role","next_action","action_deadline","risk_desc","verify_status","evidence_level","project_no","agency_name","updated_at"],
 "fact_follow_task": ["task_id","opp_id","cust_id","task_content","owner_role","task_priority","due_date","exec_status","task_result","fail_reason","created_at","closed_at"],
 "fact_alert": ["alert_id","alert_level","rule_id","object_type","object_id","trigger_value","threshold_value","impact_amt","impact_desc","owner_role","action_desc","review_date","alert_status","triggered_at","closed_at"],
 "fact_data_quality": ["issue_id","table_name","field_name","rule_id","issue_type","severity","error_count","sample_desc","action_desc","owner_role","issue_status","detected_at","closed_at"],
 "fact_hist_purchase": ["hist_id","cust_id","purchase_time_text","purchase_cat","project_name","amt_kind_tag","amt_text","amt_value","amt_unit","supplier_name","source_url","evidence_level","belong_entity","remark","updated_at"],
}

ok = True
for t in TABLES:
    name = t["table_name"]
    have = [f[0] for f in t["fields"]]
    miss = [x for x in BASELINE[name] if x not in have]
    extra = [x for x in have if x not in BASELINE[name]]
    if miss:
        ok = False
        print("MISSING", name, miss)
    print(name, "fields:", len(have), "baseline:", len(BASELINE[name]), "extra:", extra)
print("ALL BASELINE COVERED:", ok)
