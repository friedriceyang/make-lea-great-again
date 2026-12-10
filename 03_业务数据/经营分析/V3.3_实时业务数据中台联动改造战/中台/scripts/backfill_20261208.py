import json, os, sqlite3, shutil, datetime
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
SRC = os.path.join(ROOT, "data", "g3_pull_20261208.json")
rows = json.load(open(SRC, encoding="utf-8"))["rows"]
print("pull rows", len(rows))

# 0) backup
bak = os.path.join(ROOT, "data", "ops.db.bak_v10")
src = sqlite3.connect(DB); dst = sqlite3.connect(bak)
with dst: src.backup(dst)
dst.close()
print("backup", bak, os.path.getsize(bak))

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def norm_status(s):
    if s in ("状态50", "完成", "已完成"): return "完成"
    if s in ("状态-10", "已取消"): return "已取消"
    return "进行中"
for r in rows:
    r["st"] = norm_status(r["st"])
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

# 1) consolidate December canonical backend rows, archive overlapping batch rows
cur.execute("UPDATE backend_monthly SET source='归档·JD批次20261202' WHERE id=31")
cur.execute("UPDATE backend_monthly SET source='归档·JW批次20261202' WHERE id=32")
cur.execute("UPDATE backend_monthly SET source='归档·合计批次20261202' WHERE id=33")
cur.execute("UPDATE backend_monthly SET source='归档·JD批次20261207' WHERE id=34")
cur.execute("UPDATE backend_monthly SET source='归档·合计批次20261207' WHERE id=35")

# 2) upsert v37_orders by order_code, all December rows
existing = {r["order_code"]: r for r in cur.execute("SELECT order_code, amount, status FROM v37_orders WHERE period='2026-12'")}
ins = 0; upd = 0
for r in rows:
    code = r["c"]
    if code in existing:
        cur.execute("UPDATE v37_orders SET amount=?, status=?, customer_name=?, order_date=?, fetched_at=?, batch_note=? WHERE order_code=? AND period='2026-12'",
                    (r["a"], r["st"], r["n"], r["d"], now, "杨帆全量批次20261208", code))
        upd += 1
    else:
        cur.execute("""INSERT INTO v37_orders
        (order_code,source,cust_id,customer_name,order_date,period,amount,proj,channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,fetched_at,status,status_code,batch_note)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (code, r["s"], "", r["n"], r["d"], "2026-12", r["a"], r["p"], r["k"], "", 0.0, 0, "", "", "", "", now, r["st"], "", "杨帆全量批次20261208"))
        ins += 1
print("v37 inserted", ins, "updated", upd)
# 清理不在本次实取清单内的旧批次残留行（仅在 2026-12）
codes = {r["c"] for r in rows}
stale = [r["order_code"] for r in cur.execute("SELECT order_code FROM v37_orders WHERE period='2026-12'")]
for c in stale:
    if c not in codes:
        cur.execute("DELETE FROM v37_orders WHERE period='2026-12' AND order_code=?", (c,))
print("v37 stale removed", len([c for c in stale if c not in codes]))

# 3) authoritative backend_monthly rows for December
agg = cur.execute("""SELECT
 SUM(CASE WHEN status IN ('完成','已完成') THEN 1 ELSE 0 END) fc,
 COALESCE(SUM(CASE WHEN status IN ('完成','已完成') THEN amount END),0) fa,
 SUM(CASE WHEN status='已取消' THEN 1 ELSE 0 END) cc,
 COALESCE(SUM(CASE WHEN status='已取消' THEN amount END),0) ca,
 COUNT(DISTINCT order_code) c, COALESCE(SUM(amount),0) a
 FROM v37_orders WHERE period='2026-12'""").fetchone()
fc, fa, cc, ca, cnt, amt = agg["fc"], round(agg["fa"], 2), agg["cc"], round(agg["ca"], 2), agg["c"], round(agg["a"], 2)
print("v37 dec agg", cnt, amt, fc, fa, cc, ca)
cur.execute("""UPDATE backend_monthly SET order_cnt=?, amt=?, finished_cnt=?, finished_amt=?, intransit_cnt=?, intransit_amt=?, canceled_cnt=?, canceled_amt=?, basis=?, updated_at=? WHERE id=9""",
            (cnt, amt, fc, fa, cnt - fc - cc, round(amt - fa - ca, 2), cc, ca,
             "杨帆G采通后台实取全量批次20261208：JW军网+JD京东双源，salespersonId=110 权威归属；2026-12-01~12-08 累计；12-08 为进行中·非终值；原批次行已转归档，不与本行相加",
             now))
cur.execute("""UPDATE backend_monthly SET order_cnt=?, amt=?, basis=?, updated_at=? WHERE id=27""",
            (97, 417965.0, "JD京东：G3 queryJdpOrderData salesPersonId=110，12-01~12-08，12-08 进行中", now))
cur.execute("""UPDATE backend_monthly SET order_cnt=?, amt=?, basis=?, updated_at=? WHERE id=26""",
            (34, 280824.73, "JW军网：G3 order/pageList salespersonId=110（订单 salespersonId=110，展示名 salesperson 为空但归属ID可核），12-01~12-08", now))

con.commit()

# 4) audit log
cur.execute("""INSERT INTO audit_log(log_id,record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES ((SELECT COALESCE(MAX(log_id),0)+1 FROM audit_log),?,?,?,?,?,?,?,?,?)""",
            ("RPT-BRIEF-20261208-01","backend_monthly+v37_orders","INSERT/UPDATE",
             "12月台账原为分批挂账：JD 48单/238,734 + 12-02批次20单/151,454.96，JW 12月未计入",
             "12月全量：JW 34单/280,824.73 + JD 97单/417,965.00 = 131单/698,789.73；v37 去重131行，旧批次行转归档不再计入",
             "05杨炒锅","工作日经营简报-12月双源回填",now,
             "G采通后台 salespersonId=110 实取；JW展示业务员名为空但订单salespersonId=110可核；12-08 进行中非终值"))
con.commit()

print("after v37 dec:", cur.execute("SELECT COUNT(DISTINCT order_code),ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12'").fetchone()[:])
print("backend dec:", [tuple(x) for x in cur.execute("SELECT source,order_cnt,amt,updated_at FROM backend_monthly WHERE period='2026-12'")])
con.close()
print("done", now)
