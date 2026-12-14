# -*- coding: utf-8 -*-
import sqlite3, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
REPORT = r"D:\makeleagreatagain\04_工作成果\daily_brief_20261202\炒炒军团_晨间扫描_20261202.md"
NOW = "2026-12-02 08:40:00"
RID = "RPT-SCAN-20261202-01"

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
c = con.cursor()
exists = c.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", (RID,)).fetchone()
if not exists:
    c.execute(
        """INSERT INTO analysis_reports
           (report_id, title, period, basis, summary, confidence, file_path, source, created_at)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "2026-12-02 工作日晨间扫描清单", "2026-12-02",
         "只读ops.db；继承既有任务卡不重复建卡；无新增证据不造商机；未授权不外联/报价/投标/承诺",
         "今日无新增订单/商机/反馈入库；62条线索全部待验证；77户分层A13/B18/C23/D23，红冲待核7户；行动卡10张、行动池36条状态未变；741条本地比价659过期/82未过期、paper_flag=0低匹配。P0：三户审批待杨帆逐户裁决、纸品授权剩29天、JD对账阻断、P-02/P-03今日到点未开通。BI两张快照归档，12月空表。",
         "高（内部台账只读复核；外部商机与主体结论待授权核验）",
         REPORT, "12-02晨间扫描（00统筹/05取BI快照/七岗复核）", NOW))
    c.execute(
        """INSERT INTO audit_log
           (record_id, table_name, change_type, before_summary, after_summary, role, task, changed_at, basis)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (RID, "analysis_reports", "INSERT", "无12-02晨间扫描登记",
         "登记12-02晨间扫描：状态复核、任务分级P0/P1/P2/P3/阻断、BI快照归档；未改原始订单",
         "00杨炒饭", "2026-12-02 晨间主动经营扫描与任务分级", NOW, "ops.db只读巡检；BI截图留档"))
    con.commit()
    print("INSERTED", RID)
else:
    print("ALREADY EXISTS", RID)

for t in ("orders", "v37_orders", "customers", "opportunities", "action_cards", "action_pool"):
    print(t, c.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
con.close()
