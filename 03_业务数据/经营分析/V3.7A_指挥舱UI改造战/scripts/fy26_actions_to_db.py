# -*- coding: utf-8 -*-
import sqlite3, io, sys, os, shutil, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
mid = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
rep_dir = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 归档产物到中台 reports
rep_dst = os.path.join(mid, "reports")
os.makedirs(rep_dst, exist_ok=True)
for fn in ["FY26_行动任务执行备忘_20261130.md","T01_头部17户复购加固清单_20261130.md","T04_沉默户分层激活清单_20261130.md"]:
    s=os.path.join(rep_dir,fn); d=os.path.join(rep_dst,fn)
    if os.path.exists(s): shutil.copy2(s,d)

con=sqlite3.connect(db); con.row_factory=sqlite3.Row; cur=con.cursor()

# 1. 更新既有 S 线索状态
updates={
 "POOL-FY26-001":("已排除·公告截止过期","截止 2026-11-13 09:00；预算 16994 元；政府站点公告；今日 11-30 已过截止","不跟进；归档备查"),
 "POOL-FY26-002":("已排除·公告截止过期","截止 2026-11-13 09:30；预算 10000 元；政府站点公告；今日 11-30 已过截止","不跟进；归档备查"),
 "POOL-FY26-003":("待核实·疑似过期","11-19 发布询比；第三方聚合页未披露截止日；疑似已过周期，原文待核","原文截止日/预算/资质待核；未授权不投"),
 "POOL-FY26-004":("待核实·疑似过期","11-19 发布奔图粉盒；聚合页未披露截止日；疑似已过周期，原文待核","原文截止日/预算/资质待核；未授权不投"),
 "POOL-FY26-005":("待核实·疑似过期","11-19 发布硒鼓墨粉；聚合页未披露截止日；疑似已过周期，原文待核","原文截止日/预算/资质待核；未授权不投"),
 "POOL-FY26-006":("观察·资质待核","11-23 发布；中石油辽河石化 2026-2028 年度框架 49 项；截止日/准入资质待核","核中石油电子招投标平台截止日与我方供应商准入；未授权不投"),
}
for pid,(st,ev,na) in updates.items():
    cur.execute("UPDATE action_pool SET status=?, evidence=?, next_action=?, updated_at=? WHERE pool_id=?",(st,ev,na,now,pid))
    cur.execute("""INSERT INTO audit_log (record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
      VALUES (?,?,?,?,?,?,?,?,?)""",(pid,"action_pool","UPDATE",None,f"线索状态更新：{st}","01杨炒面","FY26 线索核验",now,"公告原文/公开聚合页核验"))

# 2. 新增 L1-L5 链路观察线索
links=[
 ("L01","吉林","2026 省级政务信息化运维（网络链路租赁）标段一 JLSZC20260114804","2465.01 万","投标截止 2026-12-21 10:00；不接受联合体","https://www.jl.gov.cn/ggzy/zfcg/cggg/202611/t20261127_9752399.html"),
 ("L02","辽宁鞍山","鞍山市电子政务外网链路租赁购买服务 JH26-210300-16993","416.50 万","截止日待核；服务期至 2028-01-29","http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261118_27710021.htm"),
 ("L03","辽宁","辽宁省公安厅通用通信链路租赁 LNZC2026-0479","696.47 万","截止日待核；接受联合体","https://ggzy.ln.gov.cn/jyfb/lns/zfcg/cggg/202611/t20261118_5673301.html"),
 ("L04","辽宁本溪","本溪溪湖区政府电子政务外网线路租用","未披露","获取文件至 2026-12-07","http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261127_27768632.htm"),
 ("L05","吉林","吉林市财政业务专网及互联网线路租用","309.00 万","截止日待核；不接受联合体","https://www.jl.gov.cn/ggzy/jlsggzy/jlsjyxx/jlszfcg/ccszccggg/202611/t20261124_9749347.html"),
]
ins=0
for code,region,name,budget,time,url in links:
    pid=f"POOL-FY26-{code}"
    if cur.execute("SELECT 1 FROM action_pool WHERE pool_id=?",(pid,)).fetchone(): continue
    evidence=f"公开补扫 2026-11-30；地区 {region}；项目 {name}；预算 {budget}；时间 {time}；来源 {url}"
    cur.execute("""INSERT INTO action_pool
      (pool_id,cust_id,opp_source,opp_type,evidence,hypothesis,risk,next_action,owner_role,status,blocker,exit_condition,priority,created_at,updated_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid,None,"公开标讯补扫 2026-11-30","链路线路租赁（高资质门槛）",evidence,
       "内部观察线索；运营商级专线/外网租赁，我方通信资源与投标资质未核验，不认定为可投商机",
       "资质门槛高（通信资源/集成或ISP类）；我方资质与历史同类中标记录无证据；截止日部分待核",
       "01杨炒面核我方投标资质与资源；03杨炒饼评估同类中标可行性；未授权不报名、不投标",
       "01杨炒面","待资质核验·观察","无在售资源/资质证据；外部投标待授权",
       "资质不符；无通信资源；项目截止；客户无需求即退出","P3",now,now))
    ins+=1
    cur.execute("""INSERT INTO audit_log (record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
      VALUES (?,?,?,?,?,?,?,?,?)""",(pid,"action_pool","INSERT",None,"链路线路租赁观察线索入池·待资质核验","01杨炒面","FY26 高价值品类补扫",now,"公开政府站点/采购网检索"))

con.commit()
print("更新 S 线索 6 条；新增 L 线索",ins,"条")
print("action_pool 总行数:",cur.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0])
print("audit_log 总行数:",cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
con.close()
