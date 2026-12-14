# -*- coding: utf-8 -*-
import sqlite3, io, sys, os, shutil, datetime, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
mid = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
rep_dir = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 1. 归档报告副本到中台 reports 目录
reports_dir = os.path.join(mid, "reports")
os.makedirs(reports_dir, exist_ok=True)
src_md = os.path.join(rep_dir, "FY26_12月预测与销售策略作战报告_20261130.md")
dst_md = os.path.join(reports_dir, "FY26_12月预测与销售策略作战报告_20261130.md")
shutil.copy2(src_md, dst_md)

con = sqlite3.connect(db); con.row_factory = sqlite3.Row
cur = con.cursor()

# 2. 报告元数据表（不存在则建）
cur.execute("""CREATE TABLE IF NOT EXISTS analysis_reports(
  report_id TEXT PRIMARY KEY, title TEXT, period TEXT, basis TEXT,
  summary TEXT, confidence TEXT, file_path TEXT, source TEXT, created_at TEXT)""")

report_id = "RPT-FY26-20261130-01"
summary = ("FY26复盘+12月预测：正向1251.88万/2486笔/85户；复购客户67户占78.8%；TOP10占61.9%，链路占80.1%。"
           "12月预测区间：保守158.41万/306笔、中性212.97万/384笔、乐观上限356.60万/598笔（外推非实绩）。"
           "公开检索新增东北办公耗材线索6条待核验；本地池17条工程比价单低匹配。")
cur.execute("""INSERT OR REPLACE INTO analysis_reports
  (report_id,title,period,basis,summary,confidence,file_path,source,created_at)
  VALUES (?,?,?,?,?,?,?,?,?)""",
  (report_id, "FY26 12月预测与销售策略作战报告", "2026-04-01~2026-11-28",
   "销售员=杨帆；RDC仅9月以来；成交额口径，正向与红冲分列",
   summary, "中（规模/结构高置信；成因/预测低-中置信）",
   dst_md, "FY26明细复算+公开标讯检索", now))

# 3. 标讯线索入 action_pool（去重）
leads = [
 ("S1","黑龙江","黑龙江省林业卫生学校","电脑耗材硒鼓等 69 个","2026-11-09","https://hljcg.hlj.gov.cn/mall-view/information/detail?noticeId=1300346"),
 ("S2","黑龙江","大庆市交通运输综合行政执法支队","A4纸/墨粉/走珠笔/装订机/光盘等","2026-11-09","https://hljcg.hlj.gov.cn/mall-view/information/detail?noticeId=1300544"),
 ("S3","辽宁","大连市司法局","打印机耗材（粉盒/硒鼓/墨盒）询比","2026-11-19","https://ln.bidcenter.com.cn/zhaobiao/zbkeyw-18942-0-0-1.html"),
 ("S4","辽宁","大连市统计局","奔图粉盒多型号","2026-11-19","https://ln.bidcenter.com.cn/zhaobiao/zbkeyw-18942-0-0-1.html"),
 ("S5","辽宁","大连市统计局","硒鼓墨粉（奔图/惠普/富士胶片）","2026-11-19","https://ln.bidcenter.com.cn/zhaobiao/zbkeyw-18942-0-0-1.html"),
 ("S6","辽宁","辽河石化公司","办公用品硒鼓墨盒框架 49 项","2026-11-17","https://ln.bidcenter.com.cn/zhaobiao/zbkeyw-18942-0-0-1.html"),
]
inserted=0
for i,(sid,region,buyer,item,pub,url) in enumerate(leads, start=1):
    pid=f"POOL-FY26-{i:03d}"
    exists=cur.execute("SELECT 1 FROM action_pool WHERE pool_id=?", (pid,)).fetchone()
    if exists: continue
    evidence=f"公开标讯检索 {pub}；地区 {region}；采购单位 {buyer}；标的 {item}；来源 {url}"
    cur.execute("""INSERT INTO action_pool
      (pool_id,cust_id,opp_source,opp_type,evidence,hypothesis,risk,next_action,owner_role,status,blocker,exit_condition,priority,created_at,updated_at)
      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid, None, "公开标讯检索 2026-11-30", "办公耗材比价/询比线索", evidence,
       "内部线索，待核验截止日/预算/资质与在售SKU后再评估；不认定为真实采购需求",
       "截止日/预算/资质未核实；主体未核验；供货能力待P-03核验；外部联系待P-01授权",
       "01杨炒面核验公告原文；03杨炒饼评估与我方办公品类匹配度；未授权不接触客户、不报价、不投标",
       "01杨炒面", "待验证·线索", "无真实询单证据；截止日/预算/资质待核实",
       "截止日已过；资质不符；无在售SKU；客户无需求即退出", "P2", now, now))
    inserted+=1

# 4. 审计留痕
cur.execute("""INSERT INTO audit_log (record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
  VALUES (?,?,?,?,?,?,?,?,?)""",
  (report_id,"analysis_reports","INSERT",None,"作战报告元数据入库 + 报告副本归档","06杨炒勺",
   "FY26 12月预测与销售策略作战报告",now,"明细复算+公开检索；口径见报告第十段"))
for i in range(1,inserted+1):
    cur.execute("""INSERT INTO audit_log (record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis)
      VALUES (?,?,?,?,?,?,?,?,?)""",
      (f"POOL-FY26-{i:03d}","action_pool","INSERT",None,"公开标讯办公耗材线索入池·待验证","01杨炒面",
       "FY26 标讯线索核验前置",now,"公开渠道检索；截止日/预算/资质待核实"))

con.commit()
# 核验
print("analysis_reports 行数:", cur.execute("SELECT COUNT(*) FROM analysis_reports").fetchone()[0])
print("action_pool 总行数:", cur.execute("SELECT COUNT(*) FROM action_pool").fetchone()[0])
print("本轮新插入线索:", inserted)
print("audit_log 总行数:", cur.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0])
con.close()
print("done; 报告归档:", dst_md)
