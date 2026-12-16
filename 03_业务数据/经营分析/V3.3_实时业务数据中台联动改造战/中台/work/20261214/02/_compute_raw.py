# -*- coding: utf-8 -*-
import sqlite3, json, sys, io, statistics, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/data/ops.db"
REF = datetime.date(2026,12,14)
con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()

targets = ["B0027-JLA001","B2130-BJA195","B2351-BJA227","B1089-JSB035","B4280-BJA628",
 "B2356-ZJL057","B2699-JSA327","B2917-LNF450","B0021-LNA001","B2048-AHC037"]

def q1(sql, p=()):
    return cur.execute(sql, p).fetchone()
def qall(sql, p=()):
    return [dict(r) for r in cur.execute(sql, p).fetchall()]

raw = []
for cid in targets:
    c = dict(q1("SELECT * FROM customers WHERE cust_id=?", (cid,)))
    # ---- orders table (complete, matches customers.orders/amt_wan) ----
    om = qall("""SELECT period, COUNT(*) cnt, ROUND(SUM(amt),2) amt FROM orders
        WHERE cust_id=? AND period>='2025-12' GROUP BY period ORDER BY period""", (cid,))
    ot = q1("SELECT COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=?", (cid,))
    months = [r["period"] for r in om]
    avg_amt = round(ot["amt"]/ot["n"],2) if ot["n"] else None
    monthly_avg = round(ot["n"]/len(months),2) if months else None
    # coarse l1 category from orders
    l1 = qall("""SELECT product_l1, COUNT(*) n, ROUND(SUM(amt),2) amt FROM orders
        WHERE cust_id=? GROUP BY product_l1 ORDER BY amt DESC""", (cid,))
    # ---- v37 SKU-level ----
    vrows = q1("SELECT COUNT(*) n, COUNT(DISTINCT order_code) o_n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE cust_id=?", (cid,))
    v = {"has": vrows["n"]>0}
    if vrows["n"]>0:
        dates = sorted(set(r["order_date"] for r in qall("SELECT DISTINCT order_date FROM v37_orders WHERE cust_id=? ORDER BY order_date", (cid,))))
        dd = [datetime.date.fromisoformat(d) for d in dates]
        gaps = [(dd[i]-dd[i-1]).days for i in range(1,len(dd))]
        v["order_dates"] = dates
        v["gap_median_days"] = round(statistics.median(gaps),1) if gaps else None
        v["gap_n"] = len(gaps)
        pr = qall("SELECT paper_flag, COUNT(*) n FROM v37_orders WHERE cust_id=? GROUP BY paper_flag", (cid,))
        pflag = {str(r["paper_flag"]): r["n"] for r in pr}
        tot = vrows["n"]
        v["paper_ratio"] = round(pflag.get("1",0)/tot,4)
        v["paper_kinds"] = qall("""SELECT paper_kind, COUNT(*) n FROM v37_orders
            WHERE cust_id=? AND paper_flag=1 AND paper_kind<>'' GROUP BY paper_kind ORDER BY n DESC""", (cid,))
        v["top_skus"] = qall("""SELECT sku, COUNT(*) n FROM v37_orders WHERE cust_id=?
            GROUP BY sku ORDER BY n DESC, sku LIMIT 5""", (cid,))  # noqa
        v["channels"] = qall("""SELECT channel_cat, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders
            WHERE cust_id=? GROUP BY channel_cat ORDER BY amt DESC""", (cid,))
        v["v37_monthly"] = qall("""SELECT period, COUNT(DISTINCT order_code) cnt, ROUND(SUM(a),2) amt FROM
            (SELECT order_code, period, MAX(amount) a FROM v37_orders WHERE cust_id=? GROUP BY order_code)
            GROUP BY period ORDER BY period""", (cid,))
        v["v37_orders_n"] = vrows["o_n"]
        v["v37_amt_dedup"] = round(sum(x["a"] for x in qall("""SELECT MAX(amount) a FROM v37_orders
            WHERE cust_id=? GROUP BY order_code""", (cid,))),2)
    last = c["last_date"]
    silent = (REF - datetime.date.fromisoformat(last)).days if last else None
    raw.append({
        "cust_id": cid, "name": c["name"], "tier": c["tier"],
        "amt_wan": c["amt_wan"], "orders_n": c["orders"], "last_date": last, "silent_days": silent,
        "evidence_level": c["evidence_level"], "research_status": c["research_status"],
        "main_products": c["main_products"], "demand_hypothesis_db": c["demand_hypothesis"],
        "orders_total": dict(ot), "orders_monthly": om, "orders_l1": l1,
        "avg_amt": avg_amt, "monthly_avg_orders": monthly_avg, "months_present": months,
        "v37": v,
    })

with open(r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/02/_raw.json","w",encoding="utf-8") as f:
    json.dump(raw, f, ensure_ascii=False, indent=1)

# readable report
for r in raw:
    print("="*74)
    print(f"{r['cust_id']} {r['name']} | tier {r['tier']} | {r['amt_wan']}万/{r['orders_n']}单 | 最后 {r['last_date']} | 沉默 {r['silent_days']}天 | 证据 {r['evidence_level']} | 库内状态 {r['research_status']}")
    print("  orders合计:", r["orders_total"], " 月均单数:", r["monthly_avg_orders"], " 平均单额:", r["avg_amt"])
    print("  orders按月:", [(x["period"], x["cnt"], x["amt"]) for x in r["orders_monthly"]])
    print("  orders品类:", [(x["product_l1"], x["n"], x["amt"]) for x in r["orders_l1"]])
    v = r["v37"]
    if v["has"]:
        print("  v37 去重订单:", v["v37_orders_n"], "去重金额:", v["v37_amt_dedup"], "间隔中位:", v["gap_median_days"], "天(n=",v["gap_n"],")")
        print("  v37 纸品占比:", v["paper_ratio"], "纸种:", [(x["paper_kind"],x["n"]) for x in v["paper_kinds"]])
        print("  v37 TopSKU:", [(x["sku"][:30], x["n"]) for x in v["top_skus"]])
        print("  v37 渠道:", [(x["channel_cat"],x["n"],x["amt"]) for x in v["channels"]])
        print("  v37 按月:", [(x["period"],x["cnt"],x["amt"]) for x in v["v37_monthly"]])
    else:
        print("  v37: 无 SKU 级订单行（纸品/纸种/SKU/渠道 未知）")
con.close()
