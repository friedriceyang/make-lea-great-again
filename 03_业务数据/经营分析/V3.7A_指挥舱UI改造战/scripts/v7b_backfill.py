# -*- coding: utf-8 -*-
import sqlite3, io, sys, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-30 08:35:17"
con = sqlite3.connect(DB); cur = con.cursor()

# 1) TASK-V2-006 既有任务卡回填：扫描段实触发完成，简报段待 17:00，整体保持跟踪中（不标完成）
old = cur.execute("SELECT result FROM agent_tasks WHERE task_id='TASK-V2-006'").fetchone()
old_result = old[0] if old else "无"
new_result = ("【V7B 晨间扫描段 2026-11-30 08:35 首次实触发完成】库内只读扫描：行动池活跃22(P1 14/P2 8)+关联主记录3；审批9；告警9(待核4/部分待核1/待核1/阻断1/闭环2)；商机62全部待验证未进入流程；客户分层A13/B18/C23/D23；指纹未回归(2221行/正向2207笔7,028,251.08/红冲14行-123,371.48/77户)。"
 "公开标讯4条原文复核：武汉今日09:30截止(标书窗口11-29已关)、天津12-02 08:30截止(文件窗口11-23已关)均阻断不参与；荆州12-22截止(文件获取至12-09)列P3观察；湖南框架仍征求意见预告P3。无新增有效商机，未新建卡、未外联、未报价、未投标。"
 "【待办】17:00 工作日经营简报段待实触发后再整体验收；未实际触发前不标记成功。")
cur.execute("UPDATE agent_tasks SET status='跟踪中', result=?, updated_at=? WHERE task_id='TASK-V2-006'", (new_result, NOW))

# 2) audit_log：任务卡状态变更
cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES(?,?,?,?,?,?,?,?,?)""",
 ("TASK-V2-006","agent_tasks","UPDATE", old_result[:500],
  "状态 未执行→跟踪中；晨间扫描段实触发完成并回填，简报段待17:00验收",
  "00杨炒饭","V7B 工作日晨间扫描",NOW,"库内实读；状态词表沿用既有台账"))

# 3) audit_log：扫描总览
overview = ("七岗只读扫描结论(2026-11-30 08:35)。事实分层：已证实事实=库内实读；公开来源事实=公告原文复核；内部历史数据=历史购买(不等于当前需求)；待验证假设=品类交叉/复购机会；未知=联系人/渠道/厂家授权/库存价格资质。"
 "P0：武汉WHZC-2026-00135-KJ00009今日09:30截止，临期，阻断于厂家唯一授权资质未备+标书窗口已过+P-05投标未授权，本轮不参与，需杨帆知悉。"
 "P1：APR-V2-001/002/003三户待杨帆逐户审核(批准≠发送授权)；P-02主体核验、P-03商品核验已提交待权限开通(内部目标12-02)；行动池P1 14条活跃均内部研究待验证。"
 "P2：行动池P2 8条；天津TGPC-2026-KA-0020文件窗口11-23已过，阻断不参与；告警待核A-01/A-02/A-03/A-05/A-08、部分待核A-04。"
 "P3：荆州JZSJ-202611-JZ007(文件获取至12-09)、湖南2027框架预告；P-06 19家零交易名单待核。"
 "阻断：A-09/P-04公开检索授权待申请；TASK-V2-004红冲7户+同号3组后台凭证访问阻断；P-01外联授权待申请；P-05报价投标未进入流程。")
cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES(?,?,?,?,?,?,?,?,?)""",
 ("SCAN-V7B-20261130","audit_log","SCAN","无",overview,
  "00杨炒饭","V7B 工作日晨间扫描",NOW,"库内实读ops.db(只读)+公开公告原文web.fetch复核；测试/隔离数据不计真实经营"))

# 4) audit_log：标讯复核明细
tenders = ("观察池4条公开公告原文复核(2026-11-30 08:35)："
 "①武汉WHZC-2026-00135-KJ00009｜2027武汉市直复印纸封闭式框架/28包｜截止2026-11-30 09:30｜标书获取10-30~11-29已关闭｜资格=生产厂家或厂家唯一授权供应商(承诺函/授权函+包装袋照)，不接受联合体/分包，小微扣15%｜结论：阻断不参与(授权资质未备、标书窗口已过、投标未授权、临期不足1小时)。"
 "②天津TGPC-2026-KA-0020｜2027天津复印纸框架/12包(A3/A4/再生)｜截止2026-12-02 08:30｜征集文件获取11-11~11-23已关闭｜资格=厂家/唯一授权+商标注册证或授权声明，同款仅投一包｜结论：阻断不参与(文件窗口已过、资质未备、未授权)。"
 "③荆州JZSJ-202611-JZ007｜2026荆州市直复印纸框架/26包价格优先法｜截止2026-12-22 09:00｜标书获取11-20~12-09仍开放｜资格=厂家承诺函或唯一授权，小微扣20%｜结论：P3观察，待P-04授权+厂家授权资质核验+P-05投标授权后再评估，本轮不报名。"
 "④湖南2027复印纸框架｜征求意见稿意见期11-20已过，正式公告未发布｜P3预告，继续观察。")
cur.execute("""INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
VALUES(?,?,?,?,?,?,?,?,?)""",
 ("SCAN-V7B-TENDERS","tenders","REVIEW","无",tenders,
  "01杨炒面","V7B 公开标讯复核",NOW,"公开公告原文web.fetch复核；未接触客户、未报名、未承诺"))

con.commit()
print("agent_tasks 总数", cur.execute("SELECT COUNT(*) FROM agent_tasks").fetchone()[0])
print("audit_log 总数", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
print("TASK-V2-006 状态", cur.execute("SELECT status FROM agent_tasks WHERE task_id='TASK-V2-006'").fetchone()[0])
con.close()
