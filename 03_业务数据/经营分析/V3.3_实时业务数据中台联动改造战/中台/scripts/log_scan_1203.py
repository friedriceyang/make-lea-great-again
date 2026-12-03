# -*- coding: utf-8 -*-
import sqlite3, datetime, os

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
MD = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\reports\晨间扫描_20261203.md"
NOW = "2026-12-03 08:42:00"

con = sqlite3.connect(DB)
cur = con.cursor()

# 防重复：同 report_id 已存在则跳过
exists = cur.execute("SELECT 1 FROM analysis_reports WHERE report_id=?", ("RPT-SCAN-20261203-01",)).fetchone()
if not exists:
    cur.execute("""INSERT INTO analysis_reports
        (report_id,title,period,basis,summary,confidence,file_path,source,created_at)
        VALUES (?,?,?,?,?,?,?,?,?)""",
        ("RPT-SCAN-20261203-01",
         "2026-12-03 工作日晨间扫描清单",
         "2026-12-03",
         "只读ops.db；继承既有任务卡不重复建卡；无新增证据不造商机；未授权不外联/报价/投标/承诺；三套口径不相加相减",
         "今日无新增订单/商机/反馈入库；62条线索全部待验证；77户分层A13/B18/C23/D23，红冲待核7户；行动卡10张、行动池36条状态未变；741条本地比价703过期/38未过期、paper_flag=0低匹配。P0：三户审批待杨帆逐户裁决、纸品授权剩28天、JD对账阻断、P-02/P-03逾期第1天未开通。BI两张快照归档，SPL05 12月空表，SA00黄框连续第二天偏移未命中杨帆。",
         "高（内部台账只读复核；外部商机与主体结论待授权核验）",
         MD,
         "12-03晨间扫描（00统筹/05取BI快照/七岗复核）",
         NOW))

# 审计留痕
max_id = cur.execute("SELECT COALESCE(MAX(log_id),0) FROM audit_log").fetchone()[0]
new_id = max_id + 1
cur.execute("""INSERT INTO audit_log
    (log_id,record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
    VALUES (?,?,?,?,?,?,?,?,?,?)""",
    (new_id, "RPT-SCAN-20261203-01", "analysis_reports", "INSERT",
     "无12-03晨间扫描登记",
     "登记2026-12-03晨间扫描：只读巡检计数与基线一致；任务P0/P1/P2/P3/阻断分级；BI两张快照归档；未改原始订单",
     "00杨炒饭", "2026-12-03 晨间主动经营扫描", NOW,
     "只读ops.db；事实分层；未授权不外联报价投标；继承既有卡不重复建卡"))

con.commit()
print("报告登记:", cur.execute("SELECT report_id FROM analysis_reports WHERE report_id='RPT-SCAN-20261203-01'").fetchone())
print("audit_log 新 id:", new_id)
print("analysis_reports 总数:", cur.execute("SELECT COUNT(*) FROM analysis_reports").fetchone()[0])
print("audit_log 总数:", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
con.close()
