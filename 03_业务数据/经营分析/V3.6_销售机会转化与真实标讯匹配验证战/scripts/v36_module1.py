# -*- coding: utf-8 -*-
"""
V3.6 战线一：商品机会转化候选清单（05杨炒锅聚合 / 06杨炒勺复盘 / 03杨炒饼策略）
从 V3.5 结构较窄候选中，按真实历史采购频次、金额、复购、商品组合重筛；
候选拓展品类必须在全站有真实销售证据；未采购品类不认定为客户需求。
"""
import sys, os, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "V3.3_实时业务数据中台联动改造战", "中台", "lib"))
from store import Store, now

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "V3.3_实时业务数据中台联动改造战", "中台", "data", "ops.db")

# 候选拓展品类映射：客户已购二级品类 -> 全站有销售证据的可拓展品类
# 仅使用 product_stats 中真实有成交的品类；军需/资质授权/撮合合规或服务类，不作主动拓展
CANDIDATE_MAP = {
    "链路": ["办公", "代运营服务"],
    "办公": ["链路"],
    "代运营服务": ["链路", "办公"],
}
# 全站品类销售证据（金额/客户数），写 cat_evidence
def global_cat_evidence(con):
    ev = {}
    for r in con.execute("SELECT l2, amt, cust_cnt FROM product_stats"):
        ev[r["l2"]] = f"全站销售 {r['amt']:,.2f} 元 / {r['cust_cnt']} 户购买"
    return ev

def main():
    s = Store()
    con = s.conn
    ev = global_cat_evidence(con)

    rows = con.execute("""
        SELECT cs.cust_id, c.name, cs.top_l1, cs.top_l2, cs.order_cnt, cs.amt,
               cs.repeat_l2, cs.struct_type, c.repurchase, c.tier, c.amt_wan, c.evidence_level
        FROM customer_structure cs LEFT JOIN customers c ON cs.cust_id=c.cust_id
        WHERE cs.struct_type LIKE '%较窄%'
    """).fetchall()

    selected = []
    excluded = []
    for r in rows:
        cnt, rep, amt = r["order_cnt"] or 0, r["repurchase"] or 0, r["amt"] or 0
        ratio = (rep / cnt) if cnt else 0
        # 入选硬信号：≥5 笔且复购≥4（有粘性，非一次性试探）；排除 1 单 0 复购、极低金额户
        if cnt >= 5 and rep >= 4:
            selected.append((r, cnt, rep, ratio, amt))
        else:
            excluded.append((r["cust_id"], r["name"], cnt, rep, round(amt, 2), "证据不足：笔数/复购过低，列为观察不入选"))

    # 按复购比 + 金额排序
    selected.sort(key=lambda x: (x[3], x[4]), reverse=True)

    n = 0
    for r, cnt, rep, ratio, amt in selected:
        n += 1
        existing = r["top_l2"]
        cands = CANDIDATE_MAP.get(existing, [])
        # 候选品类证据：取映射中在全站有证据的品类
        cand_with_ev = [f"{c}（{ev.get(c, '无全站成交证据，不入选候选')}）" for c in cands if c in ev]
        candidate_cat = "；".join(cand_with_ev) if cand_with_ev else "无具备全站销售证据的拓展品类，暂不入选"
        evidence_level = "高" if (ratio >= 0.8 and amt >= 10000) else "中"
        risk = ("品类高度集中于" + existing + "；主体未核验；候选品类未做供货/资质核验；跨品类需求为假设")
        s.upsert_opp_product({
            "opp_prod_id": f"OPP-PROD-{n:03d}",
            "cust_id": r["cust_id"],
            "source": "V3.6结构较窄候选重筛（真实订单频次/复购/金额）",
            "existing_l1": r["top_l1"], "existing_l2": existing,
            "order_cnt": cnt, "amt": round(amt, 2), "repurchase": rep,
            "repurchase_ratio": round(ratio, 2),
            "candidate_cat": candidate_cat,
            "cat_evidence": "；".join(ev.get(c, "") for c in cands if c in ev),
            "evidence_level": evidence_level,
            "supply_status": "待核验（本批无SKU/库存/价格/资质证据，未核验前不认定可供货）",
            "risk": risk,
            "hypothesis": "内部交叉采购假设：候选拓展品类未经客户确认，不认定为真实采购需求",
            "next_action": "内部研究：核对主体主数据与历史品类；候选品类在售SKU/准入/资质待04杨炒蛋核验；外部联系待P-01授权",
            "status": "内部研究待验证",
            "blocker": "主体未核验；供货能力待P-03核验；外部联系待P-01授权；无真实询单证据",
            "exit_condition": "主体核验不通过；候选品类无在售SKU/资质；客户明确无需求即退出",
            "owner_role": "03杨炒饼",
            "source_ref": "orders 真实订单 + customer_structure 结构标签",
        }, "05杨炒锅", "V3.6战线一商品机会转化", "品类拓展候选均以真实历史成交为依据；未采购品类不认定为需求")

    print(f"入选商品机会候选 {len(selected)} 户；观察不入选 {len(excluded)} 户")
    for r, cnt, rep, ratio, amt in selected:
        print(f"  {r['cust_id']} {r['name'][:16]} {cnt}笔/复购{rep}/{ratio:.0%} {amt:,.0f}元 已购={r['top_l2']}")
    s.export_snapshot()

if __name__ == "__main__":
    main()
