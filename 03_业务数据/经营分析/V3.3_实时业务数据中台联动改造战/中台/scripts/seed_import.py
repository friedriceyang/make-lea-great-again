# -*- coding: utf-8 -*-
"""V3.3 数据迁入：将 V3.1/V3.2 真实成果导入中台 SQLite（原始订单只读快照）。"""
import csv, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
from store import Store, now

ROOT = os.path.dirname(HERE)
V31 = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战"
V32 = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.2_首批10户客户精准经营突破战"

def rd(p):
    with open(p, encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))

def fnum(x):
    try: return float(x)
    except: return 0.0

# 参考表
v31_master = rd(os.path.join(V31, "数据底座", "客户经营主表.csv"))
v31_profile = {p["客户编码"]: p for p in rd(os.path.join(V31, "分析成果", "客户画像库.csv"))}
v31_battle = {b["客户编码"]: b for b in rd(os.path.join(V31, "分析成果", "客户经营作战清单.csv"))}
v32_rerank = {r["客户编码"]: r for r in rd(os.path.join(V32, "分析成果", "77家客户重排结果.csv"))}
v32_cards = rd(os.path.join(V32, "分析成果", "首批10户行动卡.csv"))
v32_sku = rd(os.path.join(V32, "分析成果", "商品履约核验准备清单.csv"))
v32_perm = rd(os.path.join(V32, "分析成果", "现实权限与审批待办.csv"))
v32_alert = rd(os.path.join(V32, "分析成果", "数据异常核查清单.csv"))
v31_growth = rd(os.path.join(V31, "分析成果", "增长候选清单.csv"))
facts = rd(os.path.join(V31, "数据底座", "订单交易事实表.csv"))
pick_ids = {c["客户编码"] for c in v32_cards}

s = Store()
# 重复迁入保护：若已有客户数据则先提示，不重复灌
if s.conn.execute("SELECT COUNT(*) c FROM customers").fetchone()["c"] > 0:
    print("中台已有数据，跳过迁入（如需重建请先删除 data/ops.db）"); sys.exit(0)

# 1) 客户
for m in v31_master:
    cid = m["客户编码"]; prof = v31_profile.get(cid, {}); rr = v32_rerank.get(cid, {})
    in_pick = cid in pick_ids
    card = next((c for c in v32_cards if c["客户编码"] == cid), {})
    s.upsert_customer({
        "cust_id": cid, "name": m["客户名称"],
        "tier": v31_battle[cid]["经营分层"],
        "value_priority": rr.get("经营价值优先级", ""), "action_priority": rr.get("实际行动优先级", ""),
        "risk_level": rr.get("风险等级", ""), "risk_tags": rr.get("风险信号", ""),
        "amt_wan": fnum(m["交易金额(万元)"]), "orders": int(m["订单笔数"]), "months": int(m["活跃月份数"]),
        "categories": int(m["一级品类数"]), "repurchase": int(m["复购笔数"]), "last_date": m["最近成交日期"],
        "main_products": m["主要产品"],
        "research_status": card.get("行动状态", "未研究/待建档"),
        "demand_hypothesis": next((g["增长线索"] for g in v31_growth if g["客户编码"] == cid), "暂无已验证需求假设（历史行为仅作线索）"),
        "action_status": card.get("行动状态", "待数据补全/待核查"),
        "owner_role": "杨帆", "evidence_level": prof.get("判断可信度", "低"),
        "source": "V3.1明细+V3.2重排", "note": ""
    }, "05杨炒锅", "V3.3数据迁入", "V3.1客户主表/画像库 + V3.2重排结果")

# 2) 订单只读快照
order_rows = [{"order_id": x["订单编号"], "cust_id": x["客户编码"], "period": x["业务日期"][:7],
               "channel": x["单据来源"], "product_l1": x["产品一级"], "product_l2": x["产品二级"],
               "amt": fnum(x["金额(元)"]), "source": "V3.1交易明细"} for x in facts]
n = s.insert_orders(order_rows, "05杨炒锅", "V3.3数据迁入", "V3.1订单交易事实表（只读，不回写）")

# 3) 商机线索
for i, g in enumerate(v31_growth, 1):
    s.upsert_opp({
        "opp_id": f"OPP-V31-{i:03d}", "cust_id": g["客户编码"], "source_date": "2026-09-20",
        "demand": g["增长线索"], "budget": "未获取（待验证）", "stage": "线索",
        "risk": "历史行为推导，非现有需求", "verify_status": "待验证", "owner_role": "01杨炒面",
        "next_task": "结合客户当前预算、采购计划与公开信息核验", "approval_status": "未进入流程",
        "source": "V3.1增长候选清单"
    }, "01杨炒面", "V3.3数据迁入", g["依据"])

# 4) V3.2 十户行动卡
for i, c in enumerate(v32_cards, 1):
    s.upsert_card({
        "card_id": f"V32-CARD-{i:03d}", "cust_id": c["客户编码"], "role": c["经营策略"],
        "goal": c["经营策略"], "history": "", "main_category": "", "demand_hypothesis": "",
        "entry": "", "product_direction": "", "questions": "", "next_action": c["行动内容"],
        "priority": "", "expect_result": "", "risk": c["阻断原因"], "exit_condition": "",
        "status": c["行动状态"], "blocker": c["阻断原因"], "owner_role": c["责任人"],
        "permission": c["所需权限"], "product_check": c["商品核验状态"], "entity_check": c["主体核验状态"],
        "approval_status": c["审批状态"], "source": "V3.2首批10户行动卡",
        "feedback": c["反馈字段"], "review": c["复盘字段"]
    }, "03杨炒饼", "V3.3数据迁入", "V3.2首批10户行动卡（保留客户ID与历史记录）")

# 5) SKU 核验准备
for i, x in enumerate(v32_sku, 1):
    s.add_sku_check({
        "check_id": f"SKU-V32-{i:02d}", "card_id": "", "category": x["品类(一级/二级)"],
        "sku": "待核验（本批数据无SKU明细）", "admission": x["商品准入"], "supply_source": x["供货来源"],
        "stock": x["库存"], "price": x["价格"], "qualification": x["资质授权"], "fulfill": x["履约条件"],
        "evidence": x["证据来源"], "auth_status": x["授权情况"], "status": "待核验", "source": "V3.2履约准备清单"
    }, "04杨炒蛋", "V3.3数据迁入", "历史明细品类记录，非供货证据")

# 6) 审批待办
for p in v32_perm:
    s.upsert_approval({
        "apr_id": p["待办编号"], "obj": p["事项"], "action": p["授权范围"], "status": p["当前状态"],
        "approver": p["责任岗位"], "period": p["前置条件"], "receipt": "无（未授权执行，未造示例回执）", "source": "V3.2权限审批待办"
    }, "00杨炒饭", "V3.3数据迁入", "V3.2现实权限与审批待办")

# 7) 异常告警
for a in v32_alert:
    s.upsert_alert({
        "alert_id": a["异常编号"], "type": a["异常描述"][:20], "description": a["异常描述"],
        "source": a["来源"], "scope": a["影响范围"], "method": a["核查方法"], "owner": a["责任人"],
        "status": a["状态"], "ruling": a["裁决依据"]
    }, "05杨炒锅", "V3.3数据迁入", "V3.2数据异常核查清单")

# 8) Agent 初始任务台账
tasks = [
    ("TASK-001", "05杨炒锅", "中台数据层建设与V3.1/V3.2真实数据迁入", "已完成", "SQLite建表、客户/订单/商机/行动卡/核验/审批/告警迁入完成"),
    ("TASK-002", "00杨炒饭", "V3.3改造统筹、三维优先级裁决与终验", "进行中", "统筹改造与最终验收"),
    ("TASK-003", "02杨炒粉", "首批10户主体与背景核验准备", "待启动", "待资源库2.0主数据导出"),
    ("TASK-004", "03杨炒饼", "首批10户策略与行动卡维护", "待启动", "待外部联系授权后回填反馈"),
    ("TASK-005", "04杨炒蛋", "9品类准入/库存/资质/价格核验准备", "待启动", "待需求验证确认具体SKU"),
    ("TASK-006", "01杨炒面", "军需/专项品类公开采购信息检索", "待启动", "待公开信息检索授权"),
    ("TASK-007", "06杨炒勺", "首轮反馈回填与分层滚动复盘", "待启动", "待真实跟进记录回填"),
]
for tid, role, title, status, result in tasks:
    s.upsert_task({"task_id": tid, "role": role, "title": title, "status": status, "result": result,
                   "related_cust": "", "related_card": "", "source": "V3.3"}, role, "V3.3初始化", "七岗任务台账初始化")

snap = s.export_snapshot()
print("迁入完成：客户", len(snap["customers"]), "订单", n, "商机", len(snap["opportunities"]),
      "行动卡", len(snap["cards"]), "SKU核验", len(snap["sku_checks"]),
      "审批", len(snap["approvals"]), "告警", len(snap["alerts"]), "任务", len(snap["tasks"]))
