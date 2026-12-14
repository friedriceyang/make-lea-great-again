# -*- coding: utf-8 -*-
"""V3.6 战线六：岗位台账回填、06复盘结论、订单指纹复核与快照导出。"""
import sys, os, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); con = s.conn
BASE = "V3.6销售机会转化与真实标讯匹配验证战"

tasks = [
    ("TASK-V36-002", "05杨炒锅", "商品机会数据聚合、品类证据与行动池数据支撑", "已完成",
     "18户结构较窄高复购候选入库 opportunity_products；31户证据不足列观察；全站品类销售证据取自 product_stats；行动池15项证据可追溯 orders。", "", "", BASE),
    ("TASK-V36-003", "02杨炒粉", "客户地理与主营补全（公开资料授权受限）", "已完成",
     "77户地理字段复核：省已知74、市已知50（名称地名线索，城市优先）；行业/主营/工商主体保持未知待核，未虚构；主体核验待P-02与资源库2.0主数据。", "", "", BASE),
    ("TASK-V36-004", "03杨炒饼", "机会策略判断与优先行动池编排", "已完成",
     "行动池15项（P1×9/P2×6），区分存量深耕与品类交叉拓展；每项含证据/假设/风险/下一步/阻断/退出条件；匹配结果仅内部研究，未升级外部执行。", "", "", BASE),
    ("TASK-V36-005", "04杨炒蛋", "候选商品准入/库存/价格/资质/供货核验", "待启动",
     "本批无SKU/库存/供应商/价格/资质字段，18户候选与15项行动池供货状态全部待核验；未核验前不认定可供货、不标记供货通过；待P-03与后台证据接入。", "", "", BASE),
    ("TASK-V36-006", "06杨炒勺", "V3.6 真实数据复盘", "已完成",
     "复盘：①链路基本盘粘性最强（62户购买/52户复购），办公为跨户面最宽耗材方向；②18户高复购窄结构候选具备深耕/交叉研究价值，31户证据不足暂不入选；③地理补全至省74/市50，行业主营主体仍待核；④P-04阻断无真实标讯，隔离108条经v1.1复核 M1×3/M2×96/M3×9；⑤行动池15项全部内部研究待验证。缺口：无单品/SKU/成本/库存数据，不计毛利；主体/供货/外部联系三类阻断未解。", "", "", BASE),
    ("TASK-V36-007", "00杨炒饭", "V3.6 统筹、规则审定与终验", "已完成",
     "统筹六战线；审定 v1.1 校准规则与行动池优先级；终验订单指纹未变、隔离数据未混入真实统计、成果均写入现有中台，未重建底座。", "", "", BASE),
]
for tid, role, title, status, result, rc, rcard, source in tasks:
    s.upsert_task({"task_id": tid, "role": role, "title": title, "status": status,
                   "result": result, "related_cust": rc, "related_card": rcard, "source": source},
                  role, BASE, "V3.6岗位台账；推断与假设分标；原始订单只读")

# 订单指纹复核
n, amt = con.execute("SELECT COUNT(*),ROUND(SUM(amt),2) FROM orders").fetchone()
print(f"订单指纹: {n} 笔 / {amt} 元（signed口径）")
snap = s.export_snapshot()
print("快照导出: 客户", len(snap["customers"]), "行动池", len(snap["action_pool"]),
      "商品机会", len(snap["opp_products"]), "规则版本", len(snap["rule_versions"]),
      "任务", len(snap["tasks"]))
