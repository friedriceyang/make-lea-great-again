# -*- coding: utf-8 -*-
"""05杨炒锅 · 2026-12-17 工作日经营简报回填

1) 备份 ops.db → data/backups/ops.db.bak_YYYYMMDD_HHMMSS（记字节数与 SHA256）
2) 把 17:05 G采通双源取数的新单按 order_code 增量入库（只增不改，保护既有校准值）
3) 按 v37_orders 实算重写 2026-12 权威合计 backend_monthly id=9/26/27
4) 写 audit_log 留痕

红线：不 DELETE 存量、不 UPDATE 存量金额；收货人/电话/地址字段源未提供，留空。
归属口径：双源均按 G3 接口 salespersonId=110（杨帆）筛选；JW 新增 3 单 sales 字段为空，
归属依据是接口业务员 ID 筛选，不按项目名推定，留证待后台字段级核对。
"""
import datetime
import decimal
import hashlib
import json
import os
import shutil
import sqlite3

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ZT, "data", "ops.db")
WORK = os.path.join(ZT, "work", "20261217", "17")
SRC = os.path.join(WORK, "g3_orders_pull_20261217.json")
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
    out = []
    for o in src["jw_orders"]:
        d = (o["orderTime"] or "")[:10]
        out.append(dict(order_code=o["orderCode"], source="JW军网", customer_name="",
                        order_date=d, period=d[:7], amount=float(D(str(o["price"] or 0))),
                        proj=o.get("project") or "", sales=o.get("sales") or ""))
    for o in src["jd_orders"]:
        d = o.get("orderTimeBJTDate") or (o.get("orderTimeBJT") or "")[:10]
        out.append(dict(order_code=o["jdOrderId"], source="JD京东",
                        customer_name=o.get("serverCompany") or "",
                        order_date=d, period=d[:7], amount=float(D(str(o["price"] or 0))),
                        proj=o.get("project") or "", sales=o.get("sales") or ""))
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

    # 1) 备份（文件级完整备份 + SHA256）
    os.makedirs(BAK_DIR, exist_ok=True)
    shutil.copy2(DB, BAK)
    bak_size = os.path.getsize(BAK)
    bak_hash = sha256(BAK)
    print("backup", BAK, bak_size, bak_hash)

    con = sqlite3.connect(DB)
    con.isolation_level = None
    cur = con.cursor()
    before = dec_stats(cur)
    total_before = cur.execute("select count(*) from v37_orders").fetchone()[0]
    all_codes = set(r[0] for r in cur.execute("select order_code from v37_orders"))
    seen_new = set()
    inserted, skipped, inserted_null_sales = [], [], []

    try:
        cur.execute("BEGIN IMMEDIATE")
        for r in rows:
            if r["period"] != "2026-12":
                continue
            if r["order_code"] in all_codes or r["order_code"] in seen_new:
                skipped.append(r["order_code"])
                continue
            seen_new.add(r["order_code"])
            cur.execute("""INSERT INTO v37_orders
                (order_code,source,cust_id,customer_name,order_date,period,amount,proj,
                 channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,
                 fetched_at,status,status_code,batch_note)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (r["order_code"], r["source"], "", r["customer_name"], r["order_date"],
                         r["period"], r["amount"], r["proj"], "", "", 0.0, 0, "", "", "", "",
                         NOW[:19], "进行中", "",
                         "杨帆增量批次20261217_1705（cookie直连 salespersonId=110）；"
                         "收货人/电话/地址源未提供，按隐私红线留空；JW sales字段为空的单以接口筛选ID归属，不按项目名推定"))
            inserted.append((r["order_code"], r["source"], r["order_date"], r["amount"], r["sales"]))
            if r["source"] == "JW军网" and not r["sales"]:
                inserted_null_sales.append((r["order_code"], r["order_date"], r["amount"], r["proj"]))

        after = dec_stats(cur)
        new_sum = float(D(str(after["amt"])) - D(str(before["amt"])))
        # 差额校验
        calc_ins = float(sum(D(str(x[3])) for x in inserted))
        assert abs(calc_ins - new_sum) < 0.01, (calc_ins, new_sum)

        basis9 = ("杨帆G采通后台实取：JW军网+JD京东双源，salespersonId=110 权威归属；"
                  "2026-12-01~12-17 累计 %d 单；12-17 17:05 取数（当日进行中·非终值）；"
                  "存量金额不做覆盖（保留既有校准值），仅增量入库 %d 单；"
                  "JW 新增3单sales字段为空(¥15,452.20)以接口业务员ID筛选归属并留证待核，不按项目名推定"
                  % (after["cnt"], len(inserted)))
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
                    (jw[0], jw[1], "JW军网：G3 order/pageList salespersonId=110，12-01~12-17，12-17 17:05 取数；sales姓名字段空单以接口ID归属并留证", NOW))
        cur.execute("UPDATE backend_monthly SET order_cnt=?,amt=?,basis=?,updated_at=? WHERE id=27",
                    (jd[0], jd[1], "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-17，12-17 进行中", NOW))

        cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,
                       after_summary,role,task,changed_at,basis) VALUES (?,?,?,?,?,?,?,?,?)""",
                    ("BF-05-20261217-1705", "v37_orders+backend_monthly", "BACKFILL",
                     "回填前 12月 %d单/%.2f（全表 %d 行）" % (before["cnt"], before["amt"], total_before),
                     "增量入库 %d 单 / %.2f；回填后 12月 %d单/%.2f" % (
                         len(inserted), new_sum, after["cnt"], after["amt"]),
                     ROLE, "2026-12-17 工作日经营简报-12月双源回填（17:05取数）", NOW,
                     "G采通后台 salespersonId=110 实取；备份 %s（SHA256 %s）；"
                     "JW业务员姓名字段为空的新增3单不按项目名推定，以接口筛选ID归属并留证待核" % (BAK, bak_hash[:16])))
        con.commit()
    except Exception:
        con.rollback()
        raise

    total_after = cur.execute("select count(*) from v37_orders").fetchone()[0]
    today_rows = [x for x in inserted if x[2] == "2026-12-17"]
    diff = {
        "role": ROLE, "ts": NOW, "backup": BAK, "backup_bytes": bak_size,
        "backup_sha256": bak_hash, "source": SRC,
        "pull_matched": len(rows),
        "inserted_count": len(inserted),
        "inserted": inserted,
        "inserted_jw_sales_null": inserted_null_sales,
        "skipped_existing": len(skipped),
        "new_amount_sum": new_sum,
        "dec_before": before, "dec_after": after,
        "rows_before": total_before, "rows_after": total_after,
        "by_date": {
            "2026-12-16": {"cnt": sum(1 for x in inserted if x[2] == "2026-12-16"),
                           "amt": round(sum(float(D(str(x[3]))) for x in inserted if x[2] == "2026-12-16"), 2)},
            "2026-12-17": {"cnt": len(today_rows), "amt": round(sum(float(D(str(x[3]))) for x in today_rows), 2)},
        },
        "by_source": {"JW": [jw[0], jw[1]], "JD": [jd[0], jd[1]]},
        "backend_monthly": [tuple(x) for x in cur.execute(
            "select id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,"
            "canceled_cnt,canceled_amt,updated_at from backend_monthly where id in (9,26,27)")],
    }
    con.close()
    json.dump(diff, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    p05 = os.path.join(WORK, "backfill_summary_20261217.json")
    manifest = {
        "date": "2026-12-17", "role": ROLE,
        "task": "12月双源订单增量回填与三连重建",
        "source": SRC, "backup": BAK, "backup_bytes": bak_size, "backup_sha256": bak_hash,
        "inserted_count": len(inserted), "new_amount_sum": new_sum,
        "dec_before": before, "dec_after": after, "by_source": diff["by_source"],
        "by_date": diff["by_date"],
        "items": [{"order_code": x[0], "source": x[1], "order_date": x[2], "amount": x[3], "sales": x[4]}
                  for x in inserted],
    }
    json.dump(manifest, open(p05, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({k: diff[k] for k in ("inserted_count", "new_amount_sum", "dec_before",
                                           "dec_after", "rows_before", "rows_after", "by_date",
                                           "by_source", "backend_monthly",
                                           "inserted_jw_sales_null")}, ensure_ascii=False, indent=2))
    assert total_after - total_before == len(inserted), "行数增量不符"
    print("BACKFILL_PASS", OUT, p05)


if __name__ == "__main__":
    main()