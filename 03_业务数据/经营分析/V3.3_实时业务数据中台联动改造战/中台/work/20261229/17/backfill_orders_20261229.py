# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-29 17点工作日经营简报回填
1) 备份 ops.db
2) 按 order_code 增量入库 17:08 完整分页取数的已确认归属新单（只增不改）
3) G3 业务员姓名为空的 JW 新单：按纪律只留证、不按项目名推定入个人台账，列阻断项
4) 按 v37_orders 实算重写 2026-12 backend_monthly id=9/26/27
5) 写 audit_log 留痕
红线：不 DELETE 存量、不 UPDATE 存量金额；收货人/电话/地址留空。
"""
import datetime, decimal, hashlib, json, os, shutil, sqlite3
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
WORK = os.path.join(ZT, "work", "20261229", "17")
SRC = os.path.join(WORK, "g3_orders_pull_20261229_17.json")
EVID = os.path.join(WORK, "jw_sales_evidence_20261229.json")
ROLE = "05杨炒锅"
D = decimal.Decimal
NOW_DT = datetime.datetime.now()
NOW = NOW_DT.strftime("%Y-%m-%d %H:%M:%S")
BAK_DIR = os.path.join(ZT, "data", "backups")
BAK = os.path.join(BAK_DIR, "ops.db.bak_%s" % NOW_DT.strftime("%Y%m%d_%H%M%S"))
OUT = os.path.join(WORK, "backfill_diff_%s.json" % NOW_DT.strftime("%Y%m%d_%H%M"))

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def rows_from_pull(src):
    jw = {}
    for o in src["jw_orders"]:
        d = (o["orderTime"] or "")[:10]
        k = o["orderCode"]
        if k in jw:
            jw[k]["amount"] = max(jw[k]["amount"], float(D(str(o["price"] or 0))))
            continue
        jw[k] = dict(order_code=k, source="JW军网", customer_name="", order_date=d, period=d[:7],
                     amount=float(D(str(o["price"] or 0))), proj=o.get("project") or "", sales=o.get("sales") or "")
    jd = {}
    for o in src["jd_orders"]:
        d = o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10]
        k = o["jdOrderId"]
        if k in jd:
            jd[k]["amount"] = max(jd[k]["amount"], float(D(str(o["price"] or 0))))
            continue
        jd[k] = dict(order_code=k, source="JD京东", customer_name=o.get("serverCompany") or "",
                     order_date=d, period=d[:7], amount=float(D(str(o["price"] or 0))),
                     proj=o.get("project") or "", sales=o.get("sales") or "")
    return list(jw.values()) + list(jd.values())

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
    ev = json.load(open(EVID, encoding="utf-8"))
    state_by_code = {}
    for x in ev["rows"]:
        state_by_code.setdefault(x["order_code"], []).append(x.get("state"))
    os.makedirs(BAK_DIR, exist_ok=True)
    shutil.copy2(DB, BAK)
    bak_size = os.path.getsize(BAK); bak_hash = sha256(BAK)
    print("backup", BAK, bak_size, bak_hash)
    con = sqlite3.connect(DB); con.isolation_level = None; cur = con.cursor()
    before = dec_stats(cur)
    total_before = cur.execute("select count(*) from v37_orders").fetchone()[0]
    all_codes = set(r[0] for r in cur.execute("select order_code from v37_orders"))
    seen_new = set(); inserted, skipped, inserted_null_sales, canceled_new, deferred_blank_sales = [], [], [], [], []
    try:
        cur.execute("BEGIN IMMEDIATE")
        for r in rows:
            if r["period"] != "2026-12":
                continue
            if r["order_code"] in all_codes or r["order_code"] in seen_new:
                skipped.append(r["order_code"]); continue
            seen_new.add(r["order_code"])
            # 归属纪律：JW 业务员姓名为空只留证、不按项目名推定入个人台账
            if r["source"] == "JW军网" and not (r["sales"] or "").strip():
                deferred_blank_sales.append({"order_code": r["order_code"], "order_date": r["order_date"],
                                             "amount": r["amount"], "project": r["proj"],
                                             "sales": r["sales"], "states": state_by_code.get(r["order_code"], [])})
                continue
            states = state_by_code.get(r["order_code"], [])
            is_canceled = r["source"] == "JW军网" and bool(states) and all(s == -10 for s in states)
            status = "已取消" if is_canceled else "进行中"
            status_code = "-10" if is_canceled else ""
            note = ("杨帆增量批次20261229_1708（cookie直连 salespersonId=110，JD 4804/4854 分页补齐）；"
                    "收货人/电话/地址源未提供，按隐私红线留空；"
                    "JW 业务员姓名为空单不按项目名推定，仅留证列阻断；"
                    "新增单状态未映射按进行中（推断）")
            cur.execute("""INSERT INTO v37_orders
                (order_code,source,cust_id,customer_name,order_date,period,amount,proj,
                 channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,
                 fetched_at,status,status_code,batch_note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (r["order_code"], r["source"], "", r["customer_name"], r["order_date"], r["period"],
                         r["amount"], r["proj"], "", "", 0.0, 0, "", "", "", "", NOW[:19], status, status_code, note))
            inserted.append((r["order_code"], r["source"], r["order_date"], r["amount"], r["sales"], status))
            if is_canceled: canceled_new.append((r["order_code"], r["source"], r["order_date"], r["amount"], states))
            if r["source"] == "JW军网" and not r["sales"]:
                inserted_null_sales.append((r["order_code"], r["order_date"], r["amount"], r["proj"], status, states))
        after = dec_stats(cur)
        new_sum = float(D(str(after["amt"])) - D(str(before["amt"])))
        calc_ins = float(sum(D(str(x[3])) for x in inserted))
        assert abs(calc_ins - new_sum) < 0.01, (calc_ins, new_sum)
        assert len(inserted) == 1 and abs(new_sum - 3900.0) < 0.01, (len(inserted), new_sum)
        assert len(deferred_blank_sales) == 3 and abs(sum(D(str(x["amount"])) for x in deferred_blank_sales) - D("3263.25")) < 0.01
        jw = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JW军网'""").fetchone()
        jd = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JD京东'""").fetchone()
        basis9 = ("杨帆G采通后台实取：JW军网+JD京东双源，salespersonId=110 权威归属；"
                  "2026-12-01~12-29 累计 %d 单；12-29 17:08 取数（当日进行中·非终值）；"
                  "存量金额不做覆盖（保留既有校准值），仅增量入库确认归属 %d 单；"
                  "JW 3单业务员姓名为空(¥3,263.25)按纪律只留证、不按项目名推定入个人台账并列阻断；"
                  "新增单按进行中（推断）；JD 扫描4804/%d未全量(缺50)" % (after["cnt"], len(inserted), src["jd_api_total"]))
        cur.execute("""UPDATE backend_monthly SET order_cnt=?,amt=?,finished_cnt=?,finished_amt=?,
                       intransit_cnt=?,intransit_amt=?,canceled_cnt=?,canceled_amt=?,basis=?,updated_at=? WHERE id=9""",
                    (after["cnt"], after["amt"], after["fin_cnt"], after["fin_amt"],
                     after["cnt"] - after["fin_cnt"] - after["can_cnt"],
                     float(round(D(str(after["amt"])) - D(str(after["fin_amt"])) - D(str(after["can_amt"])), 2)),
                     after["can_cnt"], after["can_amt"], basis9, NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=26",
                    (jw[0], jw[1], "JW军网：G3 order/pageList salespersonId=110，12-01~12-29 17:08 取数；业务员姓名为空单只留证不入个人台账", NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=27",
                    (jd[0], jd[1], "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-29 17:08 取数（扫描4804/%d未全量，缺50）" % src["jd_api_total"], NOW))
        cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    ("BF-05-%s" % NOW_DT.strftime("%Y%m%d-%H%M"), "v37_orders+backend_monthly", "BACKFILL",
                     "回填前 12月 %d单/%.2f（全表 %d 行）" % (before["cnt"], before["amt"], total_before),
                     "增量入库 %d 单 / %.2f；驳回/待核 %d 单 / %.2f；回填后 12月 %d单/%.2f" % (len(inserted), new_sum, len(deferred_blank_sales), sum(D(str(x["amount"])) for x in deferred_blank_sales), after["cnt"], after["amt"]),
                     ROLE, "2026-12-29 工作日经营简报-12月双源回填（17:08取数）", NOW,
                     "G采通后台 salespersonId=110 实取；备份 %s（SHA256 %s）；JW业务员姓名为空 3 单只留证不入个人台账（证据 %s，%d 行/%d 单，all_110=%s）；新增单按进行中（推断）；JD 4804/%d未全量(缺50)"
                     % (BAK, bak_hash[:16], EVID, ev["count"], len(ev["rows"]), ev["all_salesperson_id_110"], src["jd_api_total"])))
        con.commit()
    except Exception:
        con.rollback(); raise
    total_after = cur.execute("select count(*) from v37_orders").fetchone()[0]
    by_date = {}
    for x in inserted:
        by_date.setdefault(x[2], {"cnt": 0, "amt": 0.0}); by_date[x[2]]["cnt"] += 1; by_date[x[2]]["amt"] = round(by_date[x[2]]["amt"] + x[3], 2)
    diff = {"role": ROLE, "ts": NOW, "pulled_at": src["pulled_at"], "backup": BAK, "backup_bytes": bak_size, "backup_sha256": bak_hash,
            "source": SRC, "pull_matched": len(rows), "inserted_count": len(inserted), "inserted": inserted,
            "deferred_blank_sales": deferred_blank_sales, "inserted_jw_sales_null": inserted_null_sales,
            "canceled_new": canceled_new, "skipped_existing": len(skipped),
            "new_amount_sum": new_sum, "dec_before": before, "dec_after": after, "rows_before": total_before, "rows_after": total_after,
            "by_date": by_date, "by_source": {"JW": [jw[0], jw[1]], "JD": [jd[0], jd[1]]},
            "backend_monthly": [tuple(x) for x in cur.execute("select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly where id in (9,26,27)")]}
    con.close()
    json.dump(diff, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    manifest = {"date": "2026-12-29", "role": ROLE, "task": "12月双源订单增量回填与四步重建", "pulled_at": src["pulled_at"], "source": SRC,
                "backup": BAK, "backup_bytes": bak_size, "backup_sha256": bak_hash, "inserted_count": len(inserted), "new_amount_sum": new_sum,
                "dec_before": before, "dec_after": after, "by_source": diff["by_source"], "by_date": by_date, "canceled_new": canceled_new,
                "deferred_blank_sales": deferred_blank_sales, "sales_evidence": EVID,
                "items": [{"order_code": x[0], "source": x[1], "order_date": x[2], "amount": x[3], "sales": x[4], "status": x[5]} for x in inserted]}
    json.dump(manifest, open(os.path.join(WORK, "backfill_summary_20261229.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: diff[k] for k in ("inserted_count", "new_amount_sum", "dec_before", "dec_after", "rows_before", "rows_after", "by_date", "by_source", "backend_monthly", "deferred_blank_sales")}, ensure_ascii=False, indent=2))
    assert total_after - total_before == len(inserted), "行数增量不符"
    print("BACKFILL_PASS", OUT)

if __name__ == "__main__":
    main()