import json, os, sqlite3, datetime, shutil
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
SRC = os.path.join(ROOT, "data", "g3_pull_20261209.json")
rows = json.load(open(SRC, encoding="utf-8"))["rows"]
print("pull rows", len(rows))
assert len(rows) == 150, "unexpected pull count"

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 0) backup before write
bak = os.path.join(ROOT, "data", "ops.db.bak_v11")
src = sqlite3.connect(DB); dst = sqlite3.connect(bak)
with dst: src.backup(dst)
dst.close(); src.close()
print("backup", bak, os.path.getsize(bak))

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

before_total = cur.execute("SELECT COUNT(DISTINCT order_code),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12'").fetchone()
before_bm = cur.execute("SELECT order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt FROM backend_monthly WHERE id=9").fetchone()

# 1) upsert all December rows by order_code
existing = {r["order_code"]: r for r in cur.execute("SELECT order_code, amount, status FROM v37_orders WHERE period='2026-12'")}
ins = 0; upd = 0
for r in rows:
    if r["c"] in existing:
        cur.execute("""UPDATE v37_orders SET amount=?, status=?, customer_name=?, order_date=?, proj=?, channel_cat=?, fetched_at=?, batch_note=?
                       WHERE order_code=? AND period='2026-12'""",
                    (r["a"], r["st"], r["n"], r["d"], r["p"], r["k"], now, "杨帆全量批次20261209", r["c"]))
        upd += 1
    else:
        cur.execute("""INSERT INTO v37_orders
        (order_code,source,cust_id,customer_name,order_date,period,amount,proj,channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,fetched_at,status,status_code,batch_note)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (r["c"], r["s"], "", r["n"], r["d"], "2026-12", r["a"], r["p"], r["k"], "", 0.0, 0, "", "", "", "", now, r["st"], "", "杨帆全量批次20261209"))
        ins += 1
print("v37 inserted", ins, "updated", upd)

# 2) remove stale December rows absent from current pull
codes = {r["c"] for r in rows}
stale = [r["order_code"] for r in cur.execute("SELECT order_code FROM v37_orders WHERE period='2026-12'")]
removed = [c for c in stale if c not in codes]
for c in removed:
    cur.execute("DELETE FROM v37_orders WHERE period='2026-12' AND order_code=?", (c,))
print("v37 stale removed", len(removed), removed)

# 3) recompute canonical December totals
agg = cur.execute("""SELECT
 COUNT(DISTINCT order_code) c, COALESCE(SUM(amount),0) a,
 SUM(CASE WHEN status IN ('完成','已完成') THEN 1 ELSE 0 END) fc,
 COALESCE(SUM(CASE WHEN status IN ('完成','已完成') THEN amount END),0) fa,
 SUM(CASE WHEN status='已取消' THEN 1 ELSE 0 END) cc,
 COALESCE(SUM(CASE WHEN status='已取消' THEN amount END),0) ca
 FROM v37_orders WHERE period='2026-12'""").fetchone()
cnt=agg["c"]; amt=round(agg["a"],2); fc=agg["fc"]; fa=round(agg["fa"],2); cc=agg["cc"]; ca=round(agg["ca"],2)
print("dec agg", cnt, amt, fc, fa, cc, ca)
assert cnt == 150 and abs(amt - 915037.36) < 0.01, "aggregate mismatch"

basis = "杨帆G采通后台实取全量批次20261209：JW军网+JD京东双源，salespersonId=110 权威归属；2026-12-01~12-09 累计150单；12-08 晚到14笔已补入；12-09 为进行中·非终值；原批次行归档不叠加"
cur.execute("""UPDATE backend_monthly SET order_cnt=?, amt=?, finished_cnt=?, finished_amt=?, intransit_cnt=?, intransit_amt=?, canceled_cnt=?, canceled_amt=?, basis=?, updated_at=? WHERE id=9""",
            (cnt, amt, fc, fa, cnt-fc-cc, round(amt-fa-ca,2), cc, ca, basis, now))

jw = cur.execute("SELECT COUNT(DISTINCT order_code),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' AND source='JW军网'").fetchone()
jd = cur.execute("SELECT COUNT(DISTINCT order_code),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' AND source='JD京东'").fetchone()
print("jw", tuple(jw), "jd", tuple(jd))
cur.execute("UPDATE backend_monthly SET order_cnt=?, amt=?, basis=?, updated_at=? WHERE id=26",
            (jw[0], jw[1], "JW军网：G3 order/pageList salespersonId=110（订单 salespersonId=110，展示名 salesperson 为空但归属ID可核），12-01~12-09", now))
cur.execute("UPDATE backend_monthly SET order_cnt=?, amt=?, basis=?, updated_at=? WHERE id=27",
            (jd[0], jd[1], "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-09，12-09 进行中", now))

# 4) audit log
before_txt = f"12月台账 {before_bm['order_cnt']}单/{before_bm['amt']:.2f}；完成{before_bm['finished_cnt']}单/{before_bm['finished_amt']:.2f}；在途{before_bm['intransit_cnt']}单/{before_bm['intransit_amt']:.2f}；取消{before_bm['canceled_cnt']}单/{before_bm['canceled_amt']:.2f}"
after_txt = f"12月台账 {cnt}单/{amt:.2f}；完成{fc}单/{fa:.2f}；在途{cnt-fc-cc}单/{amt-fa-ca:.2f}；取消{cc}单/{ca:.2f}；新增19单/{amt-before_bm['amt']:.2f}（12-08晚到14单+12-09 5单）"
cur.execute("""INSERT INTO audit_log(log_id,record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES ((SELECT COALESCE(MAX(log_id),0)+1 FROM audit_log),?,?,?,?,?,?,?,?,?)""",
            ("RPT-BRIEF-20261209-01","backend_monthly+v37_orders","INSERT/UPDATE",before_txt,after_txt,
             "05杨炒锅","工作日经营简报-12月双源回填",now,
             "G采通后台 salespersonId=110 实取；JW salespersonId=110 可核而展示名为空；JD pageSize=200 偶发空页已改100；12-08晚到14笔据此纠正；12-09进行中非终值"))
con.commit()

print("after dec", tuple(cur.execute("SELECT COUNT(DISTINCT order_code),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12'").fetchone()))
print("backend canonical", [tuple(x) for x in cur.execute("SELECT id,source,order_cnt,amt,finished_cnt,finished_amt,intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,updated_at FROM backend_monthly WHERE period='2026-12' AND id IN (9,26,27)")])
con.close()
print("done", now)
