# -*- coding: utf-8 -*-
import sqlite3, io, sys, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
AGG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "重算聚合.json")
REPORT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_4月至今订单重算\4月至今订单重算与复盘_20261202.md"
NOW = "2026-12-02 10:10:00"
RID = "RPT-RECALC-20261202-01"

agg = json.load(open(AGG, encoding="utf-8"))
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
c = con.cursor()

# 1. 后台口径月度聚合表（轻量，独立于 orders 台账口径 / v37_orders 行级）
c.execute("""CREATE TABLE IF NOT EXISTS backend_monthly(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  period TEXT, source TEXT, order_cnt INTEGER, amt REAL,
  finished_cnt INTEGER, finished_amt REAL,
  intransit_cnt INTEGER, intransit_amt REAL,
  canceled_cnt INTEGER, canceled_amt REAL,
  basis TEXT, updated_at TEXT)""")

# 重跑幂等：清掉本轮口径旧行
c.execute("DELETE FROM backend_monthly WHERE basis=?", ("后台实取重算20261202",))

# 合计行（按月）
for m in agg["分月"]:
    c.execute("""INSERT INTO backend_monthly
      (period, source, order_cnt, amt, finished_cnt, finished_amt, intransit_cnt, intransit_amt, canceled_cnt, canceled_amt, basis, updated_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
      (m["月份"], "合计", m["单量"], m["金额_元"], m["完成_单量"], m["完成_金额_万"]*10000,
       m["在途_单量"], m["在途_金额_万"]*10000, m["取消_单量"], m["取消_金额_万"]*10000,
       "后台实取重算20261202", NOW))

# 分来源行
for s in agg["分来源分月"]:
    c.execute("""INSERT INTO backend_monthly
      (period, source, order_cnt, amt, basis, updated_at)
      VALUES (?,?,?,?,?,?)""",
      (s["月份"], s["来源"], s["单量"], s["金额_元"], "后台实取重算20261202", NOW))

# 2. 报告登记
exists = c.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", (RID,)).fetchone()
if not exists:
    c.execute("""INSERT INTO analysis_reports
      (report_id, title, period, basis, summary, confidence, file_path, source, created_at)
      VALUES (?,?,?,?,?,?,?,?,?)""",
      (RID, "2026-04-01至今 订单后台实取重算与经营复盘", "2026-04-01~2026-12-02",
       "后台G采通实取 salespersonId=110；订单级、下单时间归月；JD UTC已转+8；与台账业务日期全渠道口径不相减；未授权不外联报价投标",
       "后台实取4月至今2033单/1231.30万；JW 631/685.74万、JD 1402/545.57万；完成1894/1063.74万、在途123/53.84万、取消16/113.73万。大额取消集中6月军网投标3单92.36万；11月在途95单40.13万待复核；7组同号双状态最终状态待核验。台账7/8/10月口径缺失待补。",
       "中（后台接口实测高置信；跨口径差额、双状态成因、取消原因待核实）",
       REPORT, "4取数/5重算/6复盘/00回填", NOW))
    c.execute("""INSERT INTO audit_log
      (record_id, table_name, change_type, before_summary, after_summary, role, task, changed_at, basis)
      VALUES (?,?,?,?,?,?,?,?,?)""",
      (RID, "backend_monthly", "INSERT", "无后台订单级月度聚合",
       "写入2026-04至12后台口径月度×来源聚合18行；登记重算复盘报告",
       "00杨炒饭", "4月至今后台订单重算与中台回填", NOW, "jw_raw/jd_raw复算；未改既有orders/v37_orders"))
    con.commit()
    print("INSERTED", RID)
else:
    print("ALREADY EXISTS", RID)

# 3. 校验既有表行数未变
for t in ("orders", "v37_orders", "customers", "opportunities", "action_cards", "action_pool", "agent_tasks", "alerts", "approvals"):
    print(t, c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
print("backend_monthly:", c.execute("SELECT COUNT(*) FROM backend_monthly").fetchone()[0])
con.close()
