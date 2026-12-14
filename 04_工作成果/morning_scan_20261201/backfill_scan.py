# -*- coding: utf-8 -*-
import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
REPORT = r"D:\makeleagreatagain\04_工作成果\morning_scan_20261201\晨间扫描_20261201.md"
NOW = "2026-12-01 08:36:33"
RID = "RPT-SCAN-20261201-01"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
c = con.cursor()

# 幂等：已存在则不重复插入
exists = c.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", (RID,)).fetchone()
if not exists:
    c.execute(
        """INSERT INTO analysis_reports
           (report_id, title, period, basis, summary, confidence, file_path, source, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            RID,
            "2026-12-01 工作日晨间扫描清单",
            "2026-12-01",
            "只读 ops.db 巡检；快照时点 2026-11-30 08:35；事实分层；历史购买不等于当前需求；测试隔离数据不计真实经营",
            "今日无新增订单/商机/反馈入库，台账状态继承 11-30。分级：P0 三项（三户试点审批待杨帆逐户裁决、纸品授权剩30天续期待决策、11月JD对账阻断挂起）；P1 五项（驰展/华睿背景核实12-02、96家名单与12户外主体挂码12-02、履约台账清账12-05、T01头部17户12-03、关联定性与疑点复核12-03）；P2 行动池内部研究与主体核验补齐；P3 链路5条/框架/疑似过期线索观察；阻断 8 项（P-01/P-02/P-03/P-04/P-05/P-06、红冲同号后台、隔离测试）。无新增已核实真实商机。",
            "高（台账状态/计数可复算）；商机与成因结论为待核实/推断",
            REPORT,
            "晨间主动经营扫描（00杨炒饭统筹，只读中台巡检）",
            NOW,
        ),
    )
    c.execute(
        """INSERT INTO audit_log
           (record_id, table_name, change_type, before_summary, after_summary, role, task, changed_at, basis)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "analysis_reports", "INSERT", "无当日扫描报告登记", "登记 2026-12-01 晨间扫描清单（P0/P1/P2/P3/阻断分级）", "00杨炒饭", "工作日晨间主动经营扫描", NOW, "只读 ops.db 巡检；既有台账回填，未改原始订单"),
    )
    con.commit()
    print("INSERTED", RID)
else:
    print("ALREADY EXISTS", RID)

# 校验：不改原始订单表
for t in ("orders", "v37_orders", "customers", "opportunities"):
    n = c.execute(f"SELECT COUNT(*) n FROM {t}").fetchone()["n"]
    print(t, n)

con.close()
