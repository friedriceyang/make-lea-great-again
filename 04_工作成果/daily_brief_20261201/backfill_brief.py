# -*- coding: utf-8 -*-
import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
REPORT = r"D:\makeleagreatagain\04_工作成果\daily_brief_20261201\炒炒军团_工作日经营简报_20261201.md"
NOW = "2026-12-01 17:10:00"
RID = "RPT-BRIEF-20261201-01"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
c = con.cursor()

exists = c.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", (RID,)).fetchone()
if not exists:
    c.execute(
        """INSERT INTO analysis_reports
           (report_id, title, period, basis, summary, confidence, file_path, source, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            RID,
            "2026-12-01 工作日经营简报",
            "2026-12-01",
            "只读 ops.db 巡检；事实分层；历史购买不等于当前需求；测试隔离数据不计真实经营；未授权不外联/报价/投标/承诺",
            "今日无新订单入库、无新增已核实真实商机、无客户反馈。11月复盘（截至11-28未满月）：540笔/322.09万/47户，量驱动、新客0、回流15户69.10万；TOP10占79.2%，链路84.6%、G采通93.4%；臻庆66.07万项目属性待核。bid-radar两盘首轮试跑可投0。完成11月业绩汇总与复盘、SKU归属/选品内部核验、岗位职责固化；BI当月空表。三户试点审批、P-02/P-03/P-04权限、臻庆项目属性核实、回流/流失排查待人工决策与授权。",
            "中（总量/结构可复算高置信；大单属性/回流复购/流失原因为待核实）",
            REPORT,
            "工作日经营简报（00杨炒饭汇总发布）",
            NOW,
        ),
    )
    c.execute(
        """INSERT INTO audit_log
           (record_id, table_name, change_type, before_summary, after_summary, role, task, changed_at, basis)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "analysis_reports", "INSERT", "无当日经营简报登记", "登记 2026-12-01 工作日经营简报（十栏目+岗位明细+BI快照）", "00杨炒饭", "工作日经营简报汇总发布", NOW, "只读 ops.db 巡检；既有台账回填，未改原始订单"),
    )
    con.commit()
    print("INSERTED", RID)
else:
    print("ALREADY EXISTS", RID)

for t in ("orders", "v37_orders", "customers", "opportunities"):
    n = c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    print(t, n)

con.close()
