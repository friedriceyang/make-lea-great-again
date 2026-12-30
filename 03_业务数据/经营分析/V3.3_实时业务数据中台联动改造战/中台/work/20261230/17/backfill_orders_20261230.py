# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-30 17点工作日经营简报回填
1) 备份 ops.db（记字节数与 SHA256）
2) 本轮 G采通 12-01~12-30 实取：新候选 5 单（全为 JW 业务员姓名为空）→ 按纪律只留证、不入个人台账
3) 既有 12 月台账复核：385 单 / ¥3,258,074.11 不变；0 条入账
4) 刷新 backend_monthly id=9/26/27 依据与 updated_at（数值按 v37_orders 实算，与回填前一致）
5) 写 audit_log 留痕
红线：不 DELETE 存量、不 UPDATE 存量金额；收货人/电话/地址留空；0 条也要留痕。
"""
import datetime, decimal, hashlib, json, os, shutil, sqlite3
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
WORK = os.path.join(ZT, "work", "20261230", "17")
SRC = os.path.join(WORK, "g3_orders_pull_20261230_17.json")
AN = os.path.join(WORK, "analyze_pull_20261230.json")
EVID = os.path.join(WORK, "jw_sales_evidence_20261230.json")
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
    an = json.load(open(AN, encoding="utf-8"))
    ev = json.load(open(EVID, encoding="utf-8"))
    os.makedirs(BAK_DIR, exist_ok=True)
    shutil.copy2(DB, BAK)
    bak_size = os.path.getsize(BAK); bak_hash = sha256(BAK)
    print("backup", BAK, bak_size, bak_hash)
    con = sqlite3.connect(DB); con.isolation_level = None; cur = con.cursor()
    before = dec_stats(cur)
    total_before = cur.execute("select count(*) from v37_orders").fetchone()[0]
    max_before = cur.execute("select max(order_date) from v37_orders").fetchone()[0]
    deferred = an["new_items"]
    assert all(x["source"] == "JW军网" and not (x.get("sales") or "").strip() for x in deferred), "新候选存在非空业务员单，需重新判定"
    inserted = []
    try:
        cur.execute("BEGIN IMMEDIATE")
        after = dec_stats(cur)
        new_sum = float(D(str(after["amt"])) - D(str(before["amt"])))
        assert abs(new_sum) < 0.01, new_sum
        jw = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JW军网'""").fetchone()
        jd = cur.execute("""select count(distinct order_code),round(coalesce(sum(amount),0),2)
                            from v37_orders where period='2026-12' and source='JD京东'""").fetchone()
        deferred_sum = float(sum(D(str(x["amount"])) for x in deferred))
        basis9 = ("杨帆G采通后台实取：JW军网+JD京东双源，salespersonId=110 权威归属；"
                  "2026-12-01~12-30 累计 %d 单；12-30 17:07 复核（当日进行中·非终值）；"
                  "存量金额不做覆盖（保留既有校准值）；本轮确认归属新增 0 单；"
                  "JW 新候选 5 单业务员姓名为空(¥%s；含12-29 3单¥3,263.25、12-30 2单¥61,600)按纪律只留证、不按项目名推定入个人台账并列阻断；"
                  "JD 扫描4804/%d未全量(缺50)" % (after["cnt"], f"{deferred_sum:,.2f}", src["jd_api_total"]))
        cur.execute("""UPDATE backend_monthly SET order_cnt=?,amt=?,finished_cnt=?,finished_amt=?,
                       intransit_cnt=?,intransit_amt=?,canceled_cnt=?,canceled_amt=?,basis=?,updated_at=? WHERE id=9""",
                    (after["cnt"], after["amt"], after["fin_cnt"], after["fin_amt"],
                     after["cnt"] - after["fin_cnt"] - after["can_cnt"],
                     float(round(D(str(after["amt"])) - D(str(after["fin_amt"])) - D(str(after["can_amt"])), 2)),
                     after["can_cnt"], after["can_amt"], basis9, NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=26",
                    (jw[0], jw[1], "JW军网：G3 order/pageList salespersonId=110，12-01~12-30 17:07 复核；业务员姓名为空新单只留证不入个人台账", NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=27",
                    (jd[0], jd[1], "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-30 17:07 复核（扫描4804/%d未全量，缺50）" % src["jd_api_total"], NOW))
        cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    ("BF-05-%s" % NOW_DT.strftime("%Y%m%d-%H%M"), "v37_orders+backend_monthly", "BACKFILL",
                     "复核前 12月 %d单/%.2f（全表 %d 行，max(order_date)=%s）" % (before["cnt"], before["amt"], total_before, max_before),
                     "本批 0 条入账；新候选 %d 单 / %.2f 均 JW 业务员姓名为空，只留证并列为阻断；回填后 12月 %d单/%.2f（全表 %d 行）" % (len(deferred), deferred_sum, after["cnt"], after["amt"], total_before),
                     ROLE, "2026-12-30 工作日经营简报-12月双源复核回填（17:07取数）", NOW,
                     "G采通后台 salespersonId=110 实取；备份 %s（SHA256 %s）；JW 新候选 5 单业务员姓名为空只留证不入个人台账（证据 %s，%d 行，all_salesperson_id_110=%s）；新候选 state: %s；JD 4804/%d 未全量(缺50)"
                     % (BAK, bak_hash[:16], EVID, ev["count"], ev["all_salesperson_id_110"], {r["order_code"]: r.get("state") for r in ev["rows"]}, src["jd_api_total"])))
        con.commit()
    except Exception:
        con.rollback(); raise
    total_after = cur.execute("select count(*) from v37_orders").fetchone()[0]
    max_after = cur.execute("select max(order_date) from v37_orders").fetchone()[0]
    diff = {"role": ROLE, "ts": NOW, "pulled_at": src["pulled_at"], "backup": BAK, "backup_bytes": bak_size, "backup_sha256": bak_hash,
            "source": SRC, "pull_unique_cnt": an["pull_unique_cnt"], "pull_unique_amount": an["pull_unique_amount"],
            "inserted_count": len(inserted), "new_amount_sum": new_sum,
            "deferred_blank_sales": deferred, "deferred_sum": deferred_sum,
            "dec_before": before, "dec_after": after, "rows_before": total_before, "rows_after": total_after,
            "max_order_date_before": max_before, "max_order_date_after": max_after,
            "by_source": {"JW": [jw[0], jw[1]], "JD": [jd[0], jd[1]]},
            "backend_monthly": [tuple(x) for x in cur.execute("select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at from backend_monthly where id in (9,26,27)")]}
    con.close()
    json.dump(diff, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    manifest = {"date": "2026-12-30", "role": ROLE, "task": "12月双源订单复核回填（0条入账）与四步重建", "pulled_at": src["pulled_at"], "source": SRC,
                "backup": BAK, "backup_bytes": bak_size, "backup_sha256": bak_hash, "inserted_count": len(inserted), "new_amount_sum": new_sum,
                "dec_before": before, "dec_after": after, "by_source": diff["by_source"], "deferred_blank_sales": deferred,
                "deferred_sum": deferred_sum, "sales_evidence": EVID, "items": []}
    json.dump(manifest, open(os.path.join(WORK, "backfill_summary_20261230.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: diff[k] for k in ("inserted_count", "new_amount_sum", "dec_before", "dec_after", "rows_before", "rows_after", "max_order_date_before", "max_order_date_after", "by_source", "deferred_sum", "backend_monthly")}, ensure_ascii=False, indent=2))
    assert total_after - total_before == 0, "行数增量不符"
    print("BACKFILL_PASS", OUT)

if __name__ == "__main__":
    main()
