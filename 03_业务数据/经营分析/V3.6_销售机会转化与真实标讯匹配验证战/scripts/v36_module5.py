# -*- coding: utf-8 -*-
"""
V3.6 战线五：优先行动池（00杨炒饭 / 03杨炒饼 / 05杨炒锅 / 06杨炒勺）
综合商品拓展候选、主营、历史采购、区域、主体/供货状态、完整度、风险、权限，
形成有限数量（≤15）内部优先研究对象；无证据不入选；不凑数。
"""
import os, sys, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.6战线五优先行动池"

# 入选清单：(cust_id, 优先级, 机会类型, 机会来源)；P1 证据较强优先内部研究，P2 观察研究
POOL = [
    ("B3797-YNA570", "P1", "存量客户深耕+品类交叉拓展", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B1089-JSB035", "P1", "存量客户深耕+品类交叉拓展", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B0037-HLA001", "P1", "存量客户深耕+品类交叉拓展", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B3606-AHL479", "P1", "存量客户深耕+品类交叉拓展", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B3703-HLA462", "P1", "存量客户深耕+品类交叉拓展", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B4053-HNA467", "P1", "品类交叉拓展（结构较窄高复购）", "V3.6战线一商品机会候选重筛"),
    ("B3933-GDA624", "P1", "品类交叉拓展（结构较窄高复购）", "V3.6战线一商品机会候选重筛"),
    ("B4015-SDB585", "P1", "品类交叉拓展（结构较窄高复购）", "V3.6战线一商品机会候选重筛"),
    ("B2480-SCQ119", "P1", "品类交叉拓展（结构较窄高复购）", "V3.6战线一商品机会候选重筛"),
    ("B3591-SHA476", "P2", "存量客户深耕（沉默/品类集中待核）", "V3.2首批10户行动卡 + V3.6历史采购复核"),
    ("B3077-HBH444", "P2", "品类交叉拓展（结构较窄高复购）", "V3.2首批10户行动卡 + V3.6战线一重筛"),
    ("B3551-HNA459", "P2", "品类交叉拓展（结构较窄）", "V3.2首批10户行动卡 + V3.6战线一重筛"),
    ("B3903-HEA564", "P2", "品类交叉拓展（结构较窄）", "V3.2首批10户行动卡 + V3.6战线一重筛"),
    ("B4163-YND582", "P2", "仅内部研究（A4待数据补全）", "V3.2首批10户行动卡；仅内部研究"),
    ("B2342-HBD093", "P2", "品类交叉拓展（结构较窄高复购）", "V3.6战线一商品机会候选重筛"),
]

def fetch(cid):
    cu = c.execute("SELECT * FROM customers WHERE cust_id=?", (cid,)).fetchone()
    st = c.execute("SELECT * FROM customer_structure WHERE cust_id=?", (cid,)).fetchone()
    pf = c.execute("SELECT * FROM customer_profile WHERE cust_id=?", (cid,)).fetchone()
    return cu, st, pf

n = 0
for cid, prio, otype, source in POOL:
    cu, st, pf = fetch(cid)
    if not cu:
        print("跳过（客户不存在）:", cid); continue
    n += 1
    geo = f"{pf['province']}/{pf['city']}" if pf else "未知/未知"
    evidence = (f"分层 {cu['tier'] or '未分层'}；历史采购 {cu['orders']}笔/复购{cu['repurchase']}/"
                f"{cu['amt_wan']}万；主要品类 {cu['main_products'] or '无记录'}；地区 {geo}（名称线索推断待核）")
    hypothesis = f"候选拓展方向：{st['expand_candidate'] if st else '待分析'}（内部交叉采购假设，未经客户确认，不认定为真实需求）"
    risk = ("主体未核验；品类集中；候选品类供货/资质待核验；需求待验证；地区为名称推断；"
            + (cu['risk_tags'] or cu['risk_level'] or ""))
    next_action = ("内部研究：核对主体主数据与历史品类；候选品类在售SKU/准入/资质由04杨炒蛋核验；"
                   "外部联系待P-01授权；未授权前不接触客户、不报价、不投标、不承诺供货")
    blocker = "主体未核验；供货能力待P-03核验；外部联系待P-01授权；无真实询单证据"
    exit_condition = "主体核验不通过；候选品类无在售SKU/资质；客户明确无需求即退出"
    s.upsert_action_pool({
        "pool_id": f"POOL-V36-{n:03d}",
        "cust_id": cid,
        "opp_source": source,
        "opp_type": otype,
        "evidence": evidence,
        "hypothesis": hypothesis,
        "risk": risk,
        "next_action": next_action,
        "owner_role": "03杨炒饼",
        "status": "内部研究待验证",
        "blocker": blocker,
        "exit_condition": exit_condition,
        "priority": prio,
    }, "03杨炒饼", T, "行动池基于真实历史订单与分层；假设与事实分标；无证据不入选")

print(f"优先行动池入选 {n} 项（上限15）")
for r in c.execute("SELECT pool_id,cust_id,priority,opp_type,status FROM action_pool ORDER BY priority,pool_id"):
    print(" ", tuple(r))
s.export_snapshot()
