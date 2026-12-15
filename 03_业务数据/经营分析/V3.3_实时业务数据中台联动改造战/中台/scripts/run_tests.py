# -*- coding: utf-8 -*-
"""V3.3 真实测试 A-E。测试记录隔离标注；业务测试数据验证后清理，变更日志保留；原始订单全程不修改。"""
import os, sys, json, sqlite3, hashlib, datetime
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","lib"))
os.environ.setdefault("MLGA_RISK_COLLECT", "1")  # V34R 隔离测试放行告警/审批写入
from store import Store, DB_PATH, now

results=[]
def rec(name, ok, detail):
    results.append({"测试":name,"结果":"通过" if ok else "未通过","细节":detail})
    print(("✓" if ok else "✗"), name, "-", detail)

s=Store()
# 基线：订单只读指纹
base=s.conn.execute("SELECT COUNT(*), COALESCE(SUM(amt),0) FROM orders").fetchone()
def order_fp():
    return s.conn.execute("SELECT COUNT(*), COALESCE(SUM(amt),0) FROM orders").fetchone()

# 测试 A：客户更新
CUST="B3797-YNA570"
before=s.conn.execute("SELECT research_status FROM customers WHERE cust_id=?",(CUST,)).fetchone()["research_status"]
s.upsert_customer({
    "cust_id":CUST,"name":s.conn.execute("SELECT name FROM customers WHERE cust_id=?",(CUST,)).fetchone()["name"],
    "research_status":"内部研究已建档（V3.3测试A隔离记录）","action_status":"内部准备中",
    "note":"测试A：真实已有内部准备状态更新，非外部行动"}, "02杨炒粉","TEST-A 客户更新演练","V3.3测试：客户研究状态回填演练")
after=s.conn.execute("SELECT research_status FROM customers WHERE cust_id=?",(CUST,)).fetchone()["research_status"]
logA=s.conn.execute("SELECT * FROM audit_log WHERE record_id=? AND table_name='customers' ORDER BY log_id DESC LIMIT 1",(CUST,)).fetchone()
ref_ok=s.conn.execute("SELECT COUNT(*) c FROM customers WHERE cust_id=?",(CUST,)).fetchone()["c"]==1
fpA=order_fp()
rec("A 客户更新", after.startswith("内部研究已建档") and logA is not None and ref_ok and fpA==base,
    f"状态 {before} → {after}；关联校验={'通过' if ref_ok else '失败'}；日志={'已生成' if logA else '缺失'}；订单指纹 {fpA==base}")
# 还原客户状态（保留日志）
s.upsert_customer({"cust_id":CUST,"research_status":before,"action_status":"内部准备中","note":""},"02杨炒粉","TEST-A 还原","测试后还原，变更日志保留")

# 测试 B：行动卡更新
CARD="V32-CARD-001"
old=s.conn.execute("SELECT status FROM action_cards WHERE card_id=?",(CARD,)).fetchone()
s.update_card_status(CARD,"内部准备中（测试B：进度已回填）","测试B记录：内部资料准备进度演练","03杨炒饼","TEST-B 行动卡更新演练","V3.3测试：行动状态更新演练",
                     feedback="测试反馈字段（隔离，验证后清理）")
b=s.conn.execute("SELECT status,feedback FROM action_cards WHERE card_id=?",(CARD,)).fetchone()
logB=s.conn.execute("SELECT * FROM audit_log WHERE record_id=? AND table_name='action_cards' ORDER BY log_id DESC LIMIT 1",(CARD,)).fetchone()
cust_ref=s.conn.execute("SELECT c.cust_id FROM action_cards a JOIN customers c ON a.cust_id=c.cust_id WHERE a.card_id=?",(CARD,)).fetchone()
fpB=order_fp()
rec("B 行动卡更新", b["status"].startswith("内部准备中") and logB is not None and cust_ref is not None and fpB==base,
    f"状态 {old['status']} → {b['status']}；客户关联={'通过' if cust_ref else '失败'}；日志={'已生成' if logB else '缺失'}；订单指纹 {fpB==base}")
s.update_card_status(CARD, old["status"], "测试后还原", "03杨炒饼", "TEST-B 还原", "测试后还原")

# 测试 C：Agent 任务同步
TASK="TASK-TEST-001"
s.upsert_task({"task_id":TASK,"role":"00杨炒饭","title":"【隔离测试】中台内部维护任务","status":"进行中",
               "result":"创建中","related_cust":"","related_card":"","source":"V3.3测试"},"00杨炒饭","TEST-C 任务同步演练","V3.3测试：Agent任务生成与回填")
s.upsert_task({"task_id":TASK,"role":"00杨炒饭","title":"【隔离测试】中台内部维护任务","status":"已完成",
               "result":"测试C：任务生成→状态更新→结果回填闭环","related_cust":"","related_card":"","source":"V3.3测试"},"00杨炒饭","TEST-C 任务回填","V3.3测试：完成结果回填")
t=s.conn.execute("SELECT status,result FROM agent_tasks WHERE task_id=?",(TASK,)).fetchone()
logC=s.conn.execute("SELECT * FROM audit_log WHERE record_id=? AND table_name='agent_tasks' ORDER BY log_id DESC LIMIT 1",(TASK,)).fetchone()
fpC=order_fp()
rec("C Agent任务同步", t["status"]=="已完成" and "闭环" in t["result"] and logC is not None and fpC==base,
    f"任务 {TASK} 状态={t['status']}；日志={'已生成' if logC else '缺失'}；订单指纹 {fpC==base}")
s.conn.execute("DELETE FROM agent_tasks WHERE task_id=?",(TASK,)); s.conn.commit()

# 测试 D：数据异常识别流程
ALERT="ALERT-TEST-D"
s.upsert_alert({"alert_id":ALERT,"type":"测试异常识别","description":"【隔离测试】安全异常识别流程演练，不对应真实业务问题",
    "source":"V3.3测试","scope":"测试库","method":"写入待核告警并校验风险视图数据源","owner":"05杨炒锅","status":"待核","ruling":"测试记录，验证后清理"},
    "05杨炒锅","TEST-D 异常识别演练","V3.3测试：风险告警写入演练")
a=s.conn.execute("SELECT status FROM alerts WHERE alert_id=?",(ALERT,)).fetchone()
logD=s.conn.execute("SELECT * FROM audit_log WHERE record_id=? AND table_name='alerts' ORDER BY log_id DESC LIMIT 1",(ALERT,)).fetchone()
fpD=order_fp()
rec("D 数据异常识别", a["status"]=="待核" and logD is not None and fpD==base,
    f"告警状态={a['status']}；日志={'已生成' if logD else '缺失'}；订单指纹 {fpD==base}")
s.conn.execute("DELETE FROM alerts WHERE alert_id=?",(ALERT,)); s.conn.commit()

# 测试 E：备份与恢复方案
bak=s.backup("testE")
bak_ok=os.path.exists(bak) and os.path.getsize(bak)>0
fpE=order_fp()
rec("E 备份与恢复", bak_ok and fpE==base,
    f"备份文件 {os.path.basename(bak)}（{os.path.getsize(bak)} 字节）；恢复方案：停写后用 backup 目录时间戳副本覆盖 data/ops.db，需人工批准；本轮未执行覆盖恢复；订单指纹 {fpE==base}")

# 订单只读总校验
final=order_fp()
rec("订单只读保护", final==base, f"全程订单 {base[0]} 笔 / 金额 {round(base[1],2)}，测试前后一致")

# 导出测试记录
out=os.path.join(HERE,"..","..","沉淀文档","测试记录_V3.3.json")
os.makedirs(os.path.dirname(out),exist_ok=True)
json.dump({"测试时间":now(),"订单基线":{"笔数":base[0],"金额":round(base[1],2)},
           "测试结果":results,"备份文件":os.path.basename(bak)}, open(out,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n测试记录已写入:",out)
sys.exit(0 if all(r["结果"]=="通过" for r in results) else 1)
