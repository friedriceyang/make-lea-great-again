# -*- coding: utf-8 -*-
import sqlite3
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
NOW = "2026-11-29 13:50:00"
con = sqlite3.connect(DB); cur = con.cursor()
exist = {r[0] for r in cur.execute("SELECT task_id FROM agent_tasks").fetchall()}

tasks = [
    ("TASK-V4-001","01杨炒面","公开渠道采购商机扫描","已完成",
     "2026-11-29 13:43 检索东北(辽吉黑)+全国2027复印纸框架。结论：无新增有效窗口真实商机。新增P3观察线索1条：湖南省2027复印纸封闭式框架（需求征求意见稿，意见截止11-20，正式公告未发布，待跟踪）。既有观察池：天津TGPC-2026-KA-0020(12-02 08:30)、荆州JZSJ-202611-JZ007(12-22 09:00)、武汉WHZC-2026-00135(11-30 09:30临期)维持。已过期排除：永吉县(11-23)、辽宁某局LN20261001(11-20)、浙大四院QSZBYW260304FFGK(11-03)、桦甸(11-23已中标)、大庆总医院(10-13)、兵团(09-16)。隔离测试标讯不计商机；未报名未联系采购单位。",
     "公开标讯观察池","","V4主动经营"),
    ("TASK-V4-002","02杨炒粉/06杨炒勺","客户复购窗口与流失风险信号扫描","已完成",
     "基于v37月度历史数据(非当前意向)：11月成交24户。增长活跃：B2569宁波臻庆66.07万(10月4.85万,纸品0)、B3703博思创伟24.93万(12.33万,纸品8)、B2351中林科创茂源11.12万(地区未知待核,纸品0)、B2317中创智信武汉4.41万(0.79万,纸品1)、B2284山西创世明威2.62万(64元,纸品4)、B3591上海佰择维4.49万(0.23万,集团主体待核)、B3289领先时代天津2.31万(1.55万,纸品3)。下降/流失观察：B4053长沙舜辰1.51万(48.69万骤降,大单波动)、B2130北京浩元优量1.88万(5.11万,纸品10,红冲户)、B2356舟山永捷2.45万(3.83万,纸品5,红冲户)、B2915南京迈正1136.80元低位、B1089江苏明之远7292.96元(10889,纸品0)。信号仅历史证据，主体未核验、未授权，不触达。",
     "77户历史交易","","V4主动经营"),
    ("TASK-V4-003","05杨炒锅","中台数据与任务重复巡检","已完成",
     "巡检：customers77/opportunities62/action_cards10/action_pool25/agent_tasks48/approvals9/alerts9/sku_checks9/v37_orders2451；无重复task_id；action_pool中B3703/B3797/B4053各2条(分别来自V36重筛与V37画像双批次,非错误重复建卡,待合并去重)；订单指纹未回归：2221行/正向7,028,251.08元/红冲-123,371.48元/77户。",
     "中台","","V4主动经营"),
    ("TASK-V4-004","00杨炒饭","阻断项监控跟踪","跟踪中",
     "五类阻断项状态与V3一致、无变化：APR-V2-001/002/003待杨帆逐户审核；P-02主数据申请待开通；P-03五类商品数据待开通；红冲同号后台核查待权限；定时任务未触发(下次11-30 08:30/17:00)。未到内部目标截止日(12-02/12-04)，本轮不重复追问、不发升级提醒；状态变化时再回填。",
     "阻断监控","","V4主动经营"),
]
for t in tasks:
    if t[0] not in exist:
        cur.execute("INSERT INTO agent_tasks(task_id,role,title,status,result,related_cust,related_card,source,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (*t, NOW, NOW))
        cur.execute("INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
                    (t[0],"agent_tasks","INSERT","无",f"任务 {t[0]} 状态 {t[3]}",t[1],"V4 台账回填",NOW,"既有中台台账登记，未虚构业务事实"))

con.commit()
for r in cur.execute("SELECT task_id,status FROM agent_tasks WHERE task_id LIKE 'TASK-V4-%' ORDER BY task_id").fetchall():
    print(r)
con.close()
