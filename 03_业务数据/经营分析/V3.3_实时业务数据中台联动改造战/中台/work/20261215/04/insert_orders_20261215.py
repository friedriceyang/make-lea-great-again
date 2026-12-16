# -*- coding: utf-8 -*-
"""
04杨炒蛋 · 2026-12-15 增量订单入库（只增不改）。
- 数据源：work/20261215/04/g3_orders_pull_20261215.json（cookie 直连拉取留存件）
- 目标表：v37_orders；按 order_code 去重；已存在则跳过并记录。
- 严禁 INSERT OR REPLACE / UPDATE / DELETE 存量行；单事务 BEGIN IMMEDIATE，异常 ROLLBACK。
- 写 audit_log（role=04杨炒蛋，change_type=BACKFILL）。
- 入库前后 diff 验收：行数 / max(order_date) / 金额合计 / 分日 / 分来源，存量金额一分未变。
"""
import json, os, sqlite3, datetime, sys, decimal

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
SRC = os.path.join(ZT, "work", "20261215", "04", "g3_orders_pull_20261215.json")
MANIFEST = os.path.join(ZT, "work", "20261215", "04", "backup_manifest_20261215.json")
OUT = os.path.join(ZT, "work", "20261215", "04", "insert_diff_20261215.json")
FETCHED_AT = "2026-12-15 11:07:32"
BATCH_NOTE = "杨帆增量批次20261215（cookie直连）；收货人/电话/地址字段源未提供，按隐私红线留空"
ROLE = "04杨炒蛋"

D = decimal.Decimal


def money(x):
    return D(str(x))


def load_source():
    return json.load(open(SRC, encoding="utf-8"))


def build_rows(src):
    rows = []
    for o in src.get("jw_orders", []):
        code = o["orderCode"]
        d = o["orderTime"][:10]
        rows.append({
            "order_code": code,
            "source": "JW军网",
            "cust_id": "",
            "customer_name": "",  # JW 源未返回收货人
            "order_date": d,
            "period": d[:7],
            "amount": float(money(o["price"])),
            "proj": o.get("project") or "",
            "channel_cat": "",
            "sku": "",
            "sku_num": 0.0,
            "paper_flag": 0,
            "paper_kind": "",
            "address": "",
            "contact": "",
            "phone": "",
            "fetched_at": FETCHED_AT,
            "status": "进行中",
            "status_code": "",
            "batch_note": BATCH_NOTE,
        })
    for o in src.get("jd_orders", []):
        code = o["jdOrderId"]
        d = o.get("orderTimeBJTDate") or o["orderTimeBJT"][:10]
        rows.append({
            "order_code": code,
            "source": "JD京东",
            "cust_id": "",
            "customer_name": o.get("serverCompany") or "",
            "order_date": d,
            "period": d[:7],
            "amount": float(money(o["price"])),
            "proj": o.get("project") or "",
            "channel_cat": "",
            "sku": "",
            "sku_num": 0.0,
            "paper_flag": 0,
            "paper_kind": "",
            "address": "",
            "contact": "",
            "phone": "",
            "fetched_at": FETCHED_AT,
            "status": "进行中",
            "status_code": "",
            "batch_note": BATCH_NOTE,
        })
    return rows


def stats(cur):
    n = cur.execute("select count(*) from v37_orders").fetchone()[0]
    s = cur.execute("select round(sum(amount),2) from v37_orders").fetchone()[0]
    m = cur.execute("select max(order_date) from v37_orders").fetchone()[0]
    by_date = {r[0]: (r[1], round(r[2], 2)) for r in cur.execute(
        "select order_date,count(*),round(sum(amount),2) from v37_orders group by order_date")}
    by_src = {r[0]: (r[1], round(r[2], 2)) for r in cur.execute(
        "select source,count(*),round(sum(amount),2) from v37_orders group by source")}
    return {"count": n, "amount_sum": round(s, 2), "max_date": m,
            "by_date": by_date, "by_source": by_src}


def main():
    src = load_source()
    rows = build_rows(src)
    new_sum = round(sum(money(r["amount"]) for r in rows), 2)

    con = sqlite3.connect(DB)
    con.isolation_level = None  # 手动事务
    cur = con.cursor()
    before = stats(cur)

    inserted, skipped, audit_rows = [], [], []
    try:
        cur.execute("BEGIN IMMEDIATE")
        for r in rows:
            exist = cur.execute("select 1 from v37_orders where order_code=?",
                                (r["order_code"],)).fetchone()
            if exist:
                skipped.append(r["order_code"])
                continue
            cur.execute(
                """INSERT INTO v37_orders
                (order_code,source,cust_id,customer_name,order_date,period,amount,proj,
                 channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,
                 fetched_at,status,status_code,batch_note)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (r["order_code"], r["source"], r["cust_id"], r["customer_name"], r["order_date"],
                 r["period"], r["amount"], r["proj"], r["channel_cat"], r["sku"], r["sku_num"],
                 r["paper_flag"], r["paper_kind"], r["address"], r["contact"], r["phone"],
                 r["fetched_at"], r["status"], r["status_code"], r["batch_note"]))
            inserted.append(r["order_code"])

        after = stats(cur)

        # 审计留痕（汇总一条 + 逐单摘要进 after_summary）
        basis = "源：work/20261215/04/g3_orders_pull_20261215.json；备份：data/backups/ops.db.bak_20261215_111737"
        after_summary = (
            "新增 %d 条（cookie直连增量批次20261215），合计 %.2f 元；入库后 %d 行，max(order_date)=%s。"
            "清单：%s" % (len(inserted), new_sum, after["count"], after["max_date"],
                          "；".join(inserted)))
        cur.execute(
            """INSERT INTO audit_log
            (record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            ("BF-04-20261215-01", "v37_orders", "BACKFILL",
             "入库前 %d 行，max(order_date)=%s，sum(amount)=%.2f" % (
                 before["count"], before["max_date"], before["amount_sum"]),
             after_summary, ROLE, "2026-12-15 增量订单入库（12-12~12-14）",
             datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), basis))
        con.commit()
    except Exception as e:
        con.rollback()
        raise

    after = stats(cur)
    diff = {
        "source_file": SRC,
        "backup_manifest": MANIFEST,
        "expected_new_count": len(rows),
        "inserted_count": len(inserted),
        "inserted_codes": inserted,
        "skipped_existing": skipped,
        "new_amount_sum": float(new_sum),
        "before": before,
        "after": after,
        "checks": {
            "count_delta": after["count"] - before["count"],
            "amount_delta": round(after["amount_sum"] - before["amount_sum"], 2),
            "existing_amount_unchanged": round(after["amount_sum"] - before["amount_sum"], 2) == float(new_sum),
            "max_date_before": before["max_date"],
            "max_date_after": after["max_date"],
            "by_date_after": {k: after["by_date"][k] for k in sorted(after["by_date"]) if k >= "2026-12-12"},
            "by_source_after": after["by_source"],
        },
    }
    json.dump(diff, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    con.close()
    print(json.dumps(diff, ensure_ascii=False, indent=2))

    # 硬性验收
    assert after["count"] - before["count"] == len(inserted) == len(rows) - len(skipped)
    assert round(after["amount_sum"] - before["amount_sum"], 2) == float(new_sum)
    assert after["max_date"] == "2026-12-14"
    print("ACCEPTANCE_PASS")


if __name__ == "__main__":
    main()
