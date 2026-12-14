# -*- coding: utf-8 -*-
import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
REPORT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261201_11月全月口径汇报\11月全月业绩口径汇报_20261201.md"
NOW = "2026-12-01 17:40:00"
RID = "RPT-FULLMONTH-20261201-01"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
c = con.cursor()
exists = c.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", (RID,)).fetchone()
if not exists:
    c.execute(
        """INSERT INTO analysis_reports
           (report_id, title, period, basis, summary, confidence, file_path, source, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "2026年11月全月业绩口径汇报（后台实取+台账基准双口径）", "2026-11-01~2026-11-30",
         "只读ops.db；后台raw留本地底稿；两套口径不相加不相减；无证据不认定成交；未授权不外联报价投标",
         "后台实取全月519单/318.57万（含取消9单21.39万）；剔取消510单/297.18万；已完成369单/252.56万；tail 11-29/30补40单/5.99万（全在途）。台账口径1-28正向540笔/322.09万/47户；29/30台账源未导出，后台raw无客户编码/品类/红冲，台账全月值待台账源补算。两套口径差33单/11.89万待核实。",
         "中（后台全月为接口实测高置信；台账29/30缺失、差异归因待核实）",
         REPORT, "11月全月口径汇报（05复算/06复核/00发布）", NOW))
    c.execute(
        """INSERT INTO audit_log
           (record_id, table_name, change_type, before_summary, after_summary, role, task, changed_at, basis)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "analysis_reports", "INSERT", "无11月全月双口径汇报登记",
         "登记11月全月业绩口径汇报：后台全月519/318.57万，tail 40/5.99万；台账口径1-28基准与缺口说明",
         "00杨炒饭", "11月剩余业绩补齐与全月口径汇报", NOW, "后台明细CSV复算留证；未改原始订单"))
    con.commit()
    print("INSERTED", RID)
else:
    print("ALREADY EXISTS", RID)

for t in ("orders", "v37_orders", "customers", "opportunities"):
    print(t, c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
con.close()
