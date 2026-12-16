# -*- coding: utf-8 -*-
"""02杨炒粉 只读：导出红冲负金额明细（orders 表 amt<0），核对 7 户 / -123,371.48。
mode=ro + query_only；不写库。输出 _redflush_extract.json 供证据归档。
"""
import sqlite3, json, datetime, os

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\02\_redflush_extract.json"
uri = "file:" + DB.replace("\\", "/") + "?mode=ro"
con = sqlite3.connect(uri, uri=True)
con.execute("PRAGMA query_only=ON")
cur = con.cursor()
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

SQL_DETAIL = """
SELECT o.order_id, o.cust_id, COALESCE(c.name,'(未登记客户名)'), o.period, o.channel,
       o.product_l1, o.product_l2, o.amt, o.source, o.ro
FROM orders o LEFT JOIN customers c ON o.cust_id = c.cust_id
WHERE o.amt < 0
ORDER BY o.amt ASC
"""
rows = cur.execute(SQL_DETAIL).fetchall()
records = []
for r in rows:
    records.append({
        "order_id": r[0], "cust_id": r[1], "customer_name": r[2],
        "period": r[3], "channel": r[4], "product_l1": r[5], "product_l2": r[6],
        "amt": round(float(r[7]), 2), "source": r[8], "ro_flag": r[9],
        "table": "orders",
        "sql": SQL_DETAIL.strip(),
    })

# 按客户汇总
agg = {}
for x in records:
    a = agg.setdefault(x["cust_id"], {"customer_name": x["customer_name"], "rows": 0, "sum_amt": 0.0, "order_ids": []})
    a["rows"] += 1
    a["sum_amt"] = round(a["sum_amt"] + x["amt"], 2)
    a["order_ids"].append(x["order_id"])

tot_cnt, tot_sum = cur.execute("SELECT COUNT(*), ROUND(SUM(amt),2) FROM orders WHERE amt<0").fetchone()
v37_neg = cur.execute("SELECT COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE amount<0").fetchone()

# 这些客户在 v37_orders 中的正向历史（内部历史数据，仅计数/金额）
v37_history = {}
for cid in agg:
    h = cur.execute("SELECT COUNT(*), ROUND(SUM(amount),2), MAX(order_date) FROM v37_orders WHERE cust_id=?", (cid,)).fetchone()
    v37_history[cid] = {"v37_rows": h[0], "v37_amt": h[1], "v37_last_date": h[2]}

result = {
    "query_time": now,
    "db_path": DB,
    "open_mode": "sqlite3 file:URI mode=ro; PRAGMA query_only=ON; 无写操作",
    "summary": {
        "negative_row_count": tot_cnt,
        "negative_sum_amt": round(float(tot_sum), 2),
        "distinct_customer_count": len(agg),
        "v37_orders_negative_rows": v37_neg[0],
        "v37_orders_negative_sum": None if v37_neg[1] is None else round(float(v37_neg[1]), 2),
        "note": "负金额仅存在于历史 orders 表（V3.1交易明细口径）；v37_orders 为正向订单口径，无负金额行。"
    },
    "customers": [
        {"cust_id": cid, **agg[cid], **v37_history.get(cid, {})} for cid in sorted(agg)
    ],
    "records": records,
    "blockers": [
        "后台红冲/退款凭证（原正向单据关联、退款/折让/跨期红冲背景、责任归属）权限不足，本轮未取得；库内仅 ro 标记=1，无凭证号、原因字段。",
        "orders 表无独立下单日期字段，仅有 period（月份）；精确日期待后台凭证核对。",
        "A-05 告警状态仍为「待核」：核查完成前上述 7 户不具备外部行动资格。"
    ],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
print("customers:", len(agg))
for cid, a in agg.items():
    print(cid, a["customer_name"], a["rows"], a["sum_amt"])
print("written:", OUT)
con.close()
