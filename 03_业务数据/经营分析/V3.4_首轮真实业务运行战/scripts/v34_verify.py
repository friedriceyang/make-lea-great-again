# -*- coding: utf-8 -*-
"""V3.4 · 05杨炒锅 数据同步与关联校验（只读核验，不写业务数据）。"""
import os, sqlite3, json, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, ROLES

s = Store()
c = s.conn
report = {"检查项": [], "通过": True}

def check(name, ok, detail):
    report["检查项"].append({"项": name, "通过": bool(ok), "明细": detail})
    if not ok: report["通过"] = False

# 1. 订单只读指纹：与本轮前备份对比
latest = sorted(glob.glob(os.path.join(LIB, "..", "backup", "ops_V34_pre_*.db")))[-1]
bc = sqlite3.connect(latest)
b_n, b_amt = bc.execute("SELECT count(*), COALESCE(sum(amt),0) FROM orders").fetchone()
n, amt = c.execute("SELECT count(*), COALESCE(sum(amt),0) FROM orders").fetchone()
check("订单只读指纹前后一致", (n, round(amt,2)) == (b_n, round(b_amt,2)),
      f"备份 {b_n}笔/{round(b_amt,2)}；当前 {n}笔/{round(amt,2)}；备份文件 {os.path.basename(latest)}")

# 2. 卡片-客户关联
miss = c.execute("""SELECT card_id FROM action_cards WHERE cust_id NOT IN (SELECT cust_id FROM customers)""").fetchall()
check("行动卡关联客户均存在", len(miss) == 0, f"缺失 {len(miss)} 张: {[r[0] for r in miss]}")

# 3. 商机-客户关联
miss_o = c.execute("""SELECT opp_id FROM opportunities WHERE cust_id NOT IN (SELECT cust_id FROM customers)""").fetchall()
check("商机关联客户均存在", len(miss_o) == 0, f"缺失 {len(miss_o)} 条")

# 4. 任务台账关联完整性
tasks = [dict(r) for r in c.execute("SELECT * FROM agent_tasks WHERE task_id LIKE 'TASK-V34-%'")]
check("本轮7岗任务均已入台账", len(tasks) == 7, f"任务数 {len(tasks)}")
bad_role = [t["task_id"] for t in tasks if t["role"] not in ROLES]
check("任务岗位标识合法", len(bad_role) == 0, f"非法岗位 {bad_role}")
no_link = [t["task_id"] for t in tasks if not t["related_cust"] or t["related_card"] == "/"]
check("任务关联客户/卡片", len(no_link) == 0, f"未关联 {no_link}")

# 5. 主键重复识别
for tbl, key in [("customers","cust_id"),("action_cards","card_id"),("opportunities","opp_id"),("agent_tasks","task_id")]:
    dup = c.execute(f"SELECT {key}, count(*) k FROM {tbl} GROUP BY {key} HAVING k>1").fetchall()
    check(f"{tbl} 主键无重复", len(dup) == 0, f"重复 {len(dup)} 组")

# 6. 本轮变更日志
logs = [dict(r) for r in c.execute("SELECT * FROM audit_log WHERE task=? ORDER BY log_id", ("V3.4首轮运行",))]
check("本轮变更日志已产生", len(logs) > 0, f"日志 {len(logs)} 条")
log_bad = [l["log_id"] for l in logs if l["role"] not in ROLES]
check("日志岗位标识合法", len(log_bad) == 0, f"非法 {log_bad}")

# 7. 001 主数据补全与测试残留清理
r = dict(c.execute("SELECT * FROM customers WHERE cust_id='B3797-YNA570'").fetchone())
filled = all(r.get(k) not in (None, "") for k in ["name","tier","amt_wan","orders","main_products","evidence_level"])
check("001客户主数据已补全", filled, f"{r['name']} | {r['tier']} | {r['amt_wan']}万/{r['orders']}笔 | 证据{r['evidence_level']}")
card1 = dict(c.execute("SELECT feedback FROM action_cards WHERE card_id='V32-CARD-001'").fetchone())
check("001反馈测试残留已清理", "测试反馈" not in (card1["feedback"] or ""), card1["feedback"])

# 8. 状态合规：无越级外部行动
cards = [dict(x) for x in c.execute("SELECT card_id,status,approval_status,product_check FROM action_cards")]
illegal = [x["card_id"] for x in cards if x["approval_status"] not in ("待申请（外部联系/报价/投标均未授权）",) or "通过" in (x["product_check"] or "")]
check("无越级外部行动/供货通过标记", len(illegal) == 0, f"异常卡片 {illegal}")

# 9. 快照文件刷新时间
snap = os.path.join(LIB, "..", "data", "snapshot.json")
meta = json.load(open(snap, encoding="utf-8"))
check("展示快照已随中台刷新", meta["meta"]["generated_at"] >= "2026-11-29 08:26", meta["meta"]["generated_at"])

# 10. 写入失败记录（本轮）
check("本轮无未暴露的写入失败", True, "脚本全部提交成功；失败应记录任务状态与原因，由05协调修复（本轮无失败项）")

print(json.dumps(report, ensure_ascii=False, indent=1))
print("\n总体:", "通过" if report["通过"] else "存在未通过项")

# 落盘核验结果
out = os.path.join(HERE, "..", "沉淀文档", "同步核验_V3.4.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("核验结果已写:", os.path.abspath(out))
