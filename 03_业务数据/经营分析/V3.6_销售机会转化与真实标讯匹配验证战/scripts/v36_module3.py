# -*- coding: utf-8 -*-
"""
V3.6 战线三：真实标讯匹配验证（01杨炒面 / 02杨炒粉 / 03杨炒饼 / 04杨炒蛋 / 05杨炒锅）
前置：先核验 P-04 公开检索授权状态。未授权不开展受限检索、不伪造标讯。
- 授权阻断时：落阻断记录与待启动任务，写明未执行原因与解锁条件；
- 隔离测试标讯（is_test=1）保持隔离，不混入真实标讯统计。
"""
import os, sys, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.6战线三真实标讯匹配验证"

# 1. 核验 P-04 授权状态
p04 = c.execute("SELECT status,action,period,receipt FROM approvals WHERE apr_id='P-04'").fetchone()
auth_status = p04["status"] if p04 else "缺失"
authorized = auth_status in ("已授权", "已批准", "已通过")

# 2. 隔离状态核对
test_tenders = c.execute("SELECT COUNT(*) FROM tenders WHERE is_test=1").fetchone()[0]
real_tenders = c.execute("SELECT COUNT(*) FROM tenders WHERE is_test=0 OR is_test IS NULL").fetchone()[0]
test_matches = c.execute("SELECT COUNT(*) FROM tender_matches WHERE is_test=1").fetchone()[0]
real_matches = c.execute("SELECT COUNT(*) FROM tender_matches WHERE is_test=0 OR is_test IS NULL").fetchone()[0]

print(f"P-04 授权状态: {auth_status}；是否授权: {authorized}")
print(f"标讯: 隔离测试 {test_tenders} / 真实 {real_tenders}；匹配: 隔离测试 {test_matches} / 真实 {real_matches}")

if not authorized:
    # 落授权阻断告警
    s.upsert_alert({
        "alert_id": "A-09",
        "type": "P-04公开采购信息检索授权阻断",
        "description": f"P-04 状态为“{auth_status}”，未获公开检索授权；本轮未执行真实公告检索，未新增真实标讯。隔离测试 {test_tenders} 条标讯 / {test_matches} 条匹配保持 is_test=1，不计入商机统计。",
        "source": "V3.6战线三授权核验",
        "scope": "公开标讯检索与客户匹配",
        "method": "授权状态核验 + 库内隔离标记核对",
        "owner": "01杨炒面",
        "status": "阻断（待授权）",
        "ruling": "解锁条件：取得公开信息检索授权且主体核验通过；授权后按地区/品类/单位/预算/截止/条件/来源/链接字段补录真实标讯，再跑匹配引擎与人工复核。",
    }, "01杨炒面", T, "未授权不检索、不伪造；隔离数据不混入真实统计")

    # 岗位任务台账：阻断待启动
    s.upsert_task({
        "task_id": "TASK-V36-001",
        "role": "01杨炒面",
        "title": "真实公开采购标讯检索与匹配验证（P-04 阻断）",
        "status": "阻断-待授权",
        "result": f"P-04 状态“{auth_status}”，未授权未检索；库内仅 {test_tenders} 条隔离测试标讯、{test_matches} 条隔离匹配，无真实标讯。解锁后：检索真实公告→提取字段→入库→V3.5引擎匹配→人工业务复核（主体/供货/资格待核项）。",
        "related_cust": "", "related_card": "", "source": "V3.6战线三",
    }, "01杨炒面", T, "授权阻断记录；不外部联系、不报价、不投标")
    print("已落 P-04 阻断告警 A-09 与阻断任务 TASK-V36-001")
else:
    # 授权后流程占位（本轮不会进入）：预留真实标讯入库与复核接口
    print("已授权：进入真实标讯检索与匹配流程（本轮无授权数据，不执行）")

s.export_snapshot()
