# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-29 13:30:00"
con = sqlite3.connect(DB); cur = con.cursor()

# 1) 三户审批单：提交杨帆逐户审核（非已批准）
apr_updates = [
    ("APR-V2-001", "已提交·待杨帆逐户审核",
     "2026-11-29 13:30 内部中台台账登记提交；审核人杨帆；联系对象/渠道/最终沟通内容待审核确认；尚无批准回执；批准后仍须单独确认具体发送动作，审批不视为发送授权。",
     "前置：P-02主体核验通过、P-03商品核验；逐户明确授权后方可触达；审批通过≠发送授权"),
    ("APR-V2-002", "已提交·待杨帆逐户审核",
     "2026-11-29 13:30 内部中台台账登记提交；审核人杨帆；联系对象/渠道/最终沟通内容待审核确认；尚无批准回执；批准后仍须单独确认具体发送动作，审批不视为发送授权。",
     "前置：P-02主体核验通过；逐户明确授权后方可触达；审批通过≠发送授权"),
    ("APR-V2-003", "已提交·待杨帆逐户审核",
     "2026-11-29 13:30 内部中台台账登记提交；审核人杨帆；联系对象/渠道/最终沟通内容待审核确认；尚无批准回执；批准后仍须单独确认具体发送动作，审批不视为发送授权。",
     "前置：P-02主体核验通过、P-03商品核验；逐户明确授权后方可触达；审批通过≠发送授权"),
]
for aid, status, receipt, period in apr_updates:
    before = cur.execute("SELECT status,receipt,period FROM approvals WHERE apr_id=?", (aid,)).fetchone()
    cur.execute("UPDATE approvals SET status=?,receipt=?,period=? WHERE apr_id=?", (status, receipt, period, aid))
    cur.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
                (aid,"approvals","UPDATE",
                 f"status={before[0]}", f"status={status}","00杨炒饭","V3 审批提交审核",NOW,"复用APR-V2台账登记，未取得批准回执"))

# 2) P-02 主数据只读申请
before = cur.execute("SELECT status,period,receipt FROM approvals WHERE apr_id='P-02'").fetchone()
cur.execute("UPDATE approvals SET status=?,period=?,receipt=? WHERE apr_id='P-02'",
    ("已提交申请·待权限开通",
     "主责：主数据管理部门/销售运营协调人；协同：IT/系统管理员；第一批B3797/B1089/B3703，第二批P1 11户；预计处理日期2026-12-02（内部目标，非承诺）",
     "申请字段复用V2清单（工商全称/信用代码/注册地/经营范围/经营状态/关联主体，联系人后置）；内部台账已登记；尚未取得部门/IT开通回执；权限开放后实际读取并验证字段，未开通不标记核验完成。"))
cur.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
    ("P-02","approvals","UPDATE",f"status={before[0]}","status=已提交申请·待权限开通","02杨炒粉/05杨炒锅","V3 P-02申请登记",NOW,"复用既有申请单，未虚构开通状态"))

# 3) P-03 商品主数据申请
before = cur.execute("SELECT status,period,receipt FROM approvals WHERE apr_id='P-03'").fetchone()
cur.execute("UPDATE approvals SET status=?,period=?,receipt=? WHERE apr_id='P-03'",
    ("已提交申请·待权限开通",
     "采购：供应商/成本价格/商品信息协调；仓储/库存责任人：库存数据；商品管理：SKU映射；采购/合规：资质；首批仅推进B3797、B3703纸品核验，B1089不推纸品；预计2026-12-02（内部目标）",
     "映射底稿复用V2；05杨炒锅记录各数据源实际存在状态/负责人/更新时间/权限状态；不存在的数据源不虚构；未核实库存/价格/供应商/资质/履约条件前不形成报价或供货承诺。"))
cur.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
    ("P-03","approvals","UPDATE",f"status={before[0]}","status=已提交申请·待权限开通","04杨炒蛋/05杨炒锅","V3 P-03申请登记",NOW,"复用映射底稿，未造数据"))

# 4) 任务台账进展回填
task_updates = [
    ("TASK-V2-002", "待人工处理",
     "V3进展：申请已登记提交；主责主数据管理部门/销售运营协调人，协同IT/系统管理员；第一批3户、第二批P1 11户；预计2026-12-02取得开通排期（内部目标）。阻断：权限未开通，尚未实际读取字段；未开通不标记核验完成。"),
    ("TASK-V2-003", "部分完成",
     "V3进展：角色分工登记——采购负责供应商/成本价格/商品信息，仓储负责库存，商品管理负责SKU映射，采购/合规协调资质；05记录数据源存在状态/负责人/更新时间/权限状态。首批仅B3797、B3703纸品核验，B1089不推纸品。阻断：五类主数据源库内不存在，待开通接入；不虚构库存/成本/资质/供货。"),
    ("TASK-V2-004", "阻断",
     "V3进展：由销售运营协调订单后台与财务责任人；05杨炒锅取证及台账，06杨炒勺影响分析，00杨炒饭复核。阻断：后台凭证访问权限不足，尚未取得真实核查证据；证据不足不定性；原始订单不改，修复另走审批与审计。"),
]
for tid, status, result in task_updates:
    before = cur.execute("SELECT status FROM agent_tasks WHERE task_id=?", (tid,)).fetchone()
    cur.execute("UPDATE agent_tasks SET status=?,result=?,updated_at=? WHERE task_id=?", (status, result, NOW, tid))
    cur.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
                (tid,"agent_tasks","UPDATE",f"status={before[0]}",f"status={status}","00杨炒饭","V3 台账回填",NOW,"复用既有待办，未重复复算"))

con.commit()

print("== approvals 回读 ==")
for r in cur.execute("SELECT apr_id,status,approver FROM approvals ORDER BY apr_id").fetchall():
    print(r)
print("\n== tasks 回读 ==")
for r in cur.execute("SELECT task_id,status FROM agent_tasks WHERE task_id LIKE 'TASK-V2-%' ORDER BY task_id").fetchall():
    print(r)
con.close()
