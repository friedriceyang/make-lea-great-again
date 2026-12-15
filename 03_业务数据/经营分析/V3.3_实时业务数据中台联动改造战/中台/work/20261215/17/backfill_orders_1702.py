# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-15 17:02 工作日经营简报回填

1) 备份 ops.db → data/ops.db.bak_v15
2) 把 17:02 cookie 直连双源取数的新单按 order_code 增量入库（只增不改，保护既有校准值）
3) 按 v37_orders 实算重写 2026-12 权威合计 backend_monthly id=9/26/27
4) 写 audit_log 留痕

红线：不 DELETE 存量、不 UPDATE 存量金额；收货人/电话/地址字段源未提供，留空。
"""
import json, os, sqlite3, datetime, decimal

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
BAK = os.path.join(ZT, "data", "ops.db.bak_v15")
SRC = os.path.join(ZT, "work", "20261215", "17", "g3_orders_pull_20261215_1700.json")
OUT = os.path.join(ZT, "work", "20261215", "17", "backfill_diff_20261215_1702.json")
ROLE = "05杨炒锅"
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
D = decimal.Decimal


def rows_from_pull(src):
    out = []
    for o in src["jw_orders"]:
        d = (o["orderTime"] or "")[:10]
        out.append(dict(order_code=o["orderCode"], source="JW军网", customer_name="",
                        order_date=d, period=d[:7], amount=float(D(str(o["price"] or 0))),
                        proj=o.get("project") or ""))
    for o in src["jd_orders"]:
        d = o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10]
        out.append(dict(order_code=o["jdOrderId"], source="JD京东",
                        customer_name=o.get("serverCompany") or "",
                        order_date=d, period=d[:7], amount=float(D(str(o["price"] or 0))),
                        proj=o.get("project") or ""))
    return out


def dec_stats(cur):
    r = cur.execute("""select count(distinct order_code) c, round(coalesce(sum(amount),0),2) a,
        sum(case when status in ('完成','已完成') then 1 else 0 end) fc,
        round(coalesce(sum(case when status in ('完成','已完成') then amount end),0),2) fa,
        sum(case when status='已取消' then 1 else 0 end) cc,
        round(coalesce(sum(case when status='已取消' then amount end),0),2) ca
        from v37_orders where period='2026-12'""").fetchone()
    return dict(cnt=r[0], amt=r[1], fin_cnt=r[2], fin_amt=r[3], can_cnt=r[4], can_amt=r[5])


def main():
    src = json.load(open(SRC, encoding="utf-8"))
    rows = rows_from_pull(src)

    # 1) 备份
    if not os.path.exists(BAK):
        s = sqlite3.connect(DB); t = sqlite3.connect(BAK)
        with t:
            s.backup(t)
        t.close(); s.close()
    print("backup", BAK, os.path.getsize(BAK))

    con = sqlite3.connect(DB)
    con.isolation_level = None
    cur = con.cursor()
    before = dec_stats(cur)
    total_before = cur.execute("select count(*) from v37_orders").fetchone()[0]

    inserted, skipped = [], []
    try:
        cur.execute("BEGIN IMMEDIATE")
        for r in rows:
            if r["period"] != "2026-12":
                continue
            if cur.execute("select 1 from v37_orders where order_code=? and period='2026-12'",
                           (r["order_code"],)).fetchone():
                skipped.append(r["order_code"])
                continue
            cur.execute("""INSERT INTO v37_orders
                (order_code,source,cust_id,customer_name,order_date,period,amount,proj,
                 channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,
                 fetched_at,status,status_code,batch_note)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (r["order_code"], r["source"], "", r["customer_name"], r["order_date"],
                         r["period"], r["amount"], r["proj"], "", "", 0.0, 0, "", "", "", "",
                         NOW[:19], "进行中", "",
                         "杨帆增量批次20261215_1702（cookie直连）；收货人/电话/地址源未提供，按隐私红线留空"))
            inserted.append((r["order_code"], r["source"], r["order_date"], r["amount"]))

        after = dec_stats(cur)
        new_sum = round(D(str(after["amt"])) - D(str(before["amt"])), 2)

        # 2) backend_monthly 重写
        basis9 = ("杨帆G采通后台实取：JW军网+JD京东双源，salespersonId=110 权威归属；"
                  "2026-12-01~12-15 累计 %d 单；12-15 17:02 取数（当日进行中·非终值）；"
                  "存量金额不做覆盖（保留既有校准值），仅增量入库 %d 单" % (after["cnt"], len(inserted)))
        cur.execute("""UPDATE backend_monthly SET order_cnt=?,amt=?,finished_cnt=?,finished_amt=?,
                       intransit_cnt=?,intransit_amt=?,canceled_cnt=?,canceled_amt=?,basis=?,updated_at=?
                       WHERE id=9""",
                    (after["cnt"], after["amt"], after["fin_cnt"], after["fin_amt"],
                     after["cnt"] - after["fin_cnt"] - after["can_cnt"],
                     float(round(D(str(after["amt"])) - D(str(after["fin_amt"])) - D(str(after["can_amt"])), 2)),
                     after["can_cnt"], after["can_amt"], basis9, NOW))
        jw = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JW军网'""").fetchone()
        jd = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JD京东'""").fetchone()
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=26",
                    (jw[0], jw[1], "JW军网：G3 order/pageList salespersonId=110，12-01~12-15，12-15 17:02 取数", NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=27",
                    (jd[0], jd[1], "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-15，12-15 进行中", NOW))

        # 3) 审计
        cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,
                       after_summary,role,task,changed_at,basis) VALUES (?,?,?,?,?,?,?,?,?)""",
                    ("BF-05-20261215-1702", "v37_orders+backend_monthly", "BACKFILL",
                     "回填前 12月 %d单/%.2f（全表 %d 行）" % (before["cnt"], before["amt"], total_before),
                     "增量入库 %d 单 / %.2f；回填后 12月 %d单/%.2f" % (
                         len(inserted), float(new_sum), after["cnt"], after["amt"]),
                     ROLE, "2026-12-15 工作日经营简报-12月双源回填（17:02取数）", NOW,
                     "G采通后台 salespersonId=110 实取；备份 data/ops.db.bak_v15；"
                     "订单归属无法确认者不按项目名推定"))
        con.commit()
    except Exception:
        con.rollback()
        raise

    total_after = cur.execute("select count(*) from v37_orders").fetchone()[0]
    diff = {
        "role": ROLE, "ts": NOW, "backup": BAK,
        "source": SRC,
        "pull_matched": len(rows),
        "inserted_count": len(inserted),
        "inserted": inserted,
        "skipped_existing": len(skipped),
        "new_amount_sum": float(new_sum),
        "dec_before": before, "dec_after": after,
        "rows_before": total_before, "rows_after": total_after,
        "by_source": {"JW": [jw[0], jw[1]], "JD": [jd[0], jd[1]]},
        "backend_monthly": [tuple(x) for x in cur.execute(
            "select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,"
            "canceled_cnt,canceled_amt,updated_at from backend_monthly where id in (9,26,27)")],
    }
    con.close()
    json.dump(diff, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: diff[k] for k in ("inserted_count", "new_amount_sum", "dec_before",
                                           "dec_after", "rows_before", "rows_after",
                                           "by_source", "backend_monthly")},
                     ensure_ascii=False, indent=2))
    # 硬验收
    assert total_after - total_before == len(inserted), "行数增量不符"
    print("BACKFILL_PASS")


if __name__ == "__main__":
    main()