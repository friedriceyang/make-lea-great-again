# -*- coding: utf-8 -*-
# 04杨炒蛋 2026-12-15 交付风险「不可安全刷新」阻断取证（只读，不写 ops.db、不生成 12-15 风险 JSON）。
# 目的：量化「在途状态冻结于 12-11、仅账龄 +1 天重算」会造成多少等级/分数漂移，支撑阻断结论。
import json, os, sqlite3, datetime, re

ROOT = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台"
WORK = os.path.join(ROOT, "work", "20261215", "04")
RAW = os.path.join(WORK, "raw")
os.makedirs(RAW, exist_ok=True)

AS14 = datetime.date(2026, 12, 14)
AS15 = datetime.date(2026, 12, 15)

# ---- 1. 读 12-14 风险源文件与 staging 全量记录 ----
risk14 = json.load(open(os.path.join(ROOT, "data", "delivery_risk_20261214.json"), encoding="utf-8"))
recs = json.load(open(os.path.join(ROOT, "work", "20261214", "04", "_records_all.json"), encoding="utf-8"))

def grade(days, amt, brand, r4, source):
    rules, score = [], 0
    if days > 10:
        rules.append("R1超期(>10天)"); score += 3
    elif days >= 7:
        rules.append("R1临近超期(7-10天)"); score += 1
    if amt > 20000:
        rules.append("R2大额(>2万)"); score += 3
    elif amt >= 10000:
        rules.append("R2中额(1-2万)"); score += 1
    if brand or amt >= 10000:
        rules.append("R3资质/授权待核验"); score += 2
    if r4:
        rules.append("R4异常"); score += 3
    if source == "JW军网" and days >= 7:
        rules.append("R5军网渠道+在途偏长"); score += 1
    if source == "JD京东" and amt > 20000:
        rules.append("R5京东链路大额"); score += 1
    level = "高" if score >= 5 else ("中" if score >= 2 else "低")
    return score, level

mig = []
for x in recs:
    d14 = x["days"]
    d15 = (AS15 - datetime.datetime.strptime(x["order_date"], "%Y-%m-%d").date()).days
    brand = ("得力" in x["proj"]) or ("晨光" in x["proj"])
    r4 = any("R4" in r for r in x["hit_rules"])
    s14, l14 = grade(d14, x["amount"], brand, r4, x["source"])
    s15, l15 = grade(d15, x["amount"], brand, r4, x["source"])
    if l14 != l15 or s14 != s15:
        mig.append({
            "order_code": x["order_code"], "customer": x["customer"], "amount": x["amount"],
            "source": x["source"], "order_date": x["order_date"],
            "days_as_of_1214": d14, "days_as_of_1215": d15,
            "level_1214": l14, "level_if_regraded_1215": l15,
            "score_1214": s14, "score_if_regraded_1215": s15,
            "hit_rules_1214": x["hit_rules"],
        })

trans = {}
for m in mig:
    k = "%s→%s" % (m["level_1214"], m["level_if_regraded_1215"])
    trans[k] = trans.get(k, 0) + 1

# ---- 2. 库内只读基线复核 ----
con = sqlite3.connect("file:" + os.path.join(ROOT, "data", "ops.db") + "?mode=ro", uri=True)
db_max, db_rows = con.execute("SELECT MAX(order_date), COUNT(*) FROM v37_orders").fetchone()
status_rows = con.execute(
    "SELECT status, COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' GROUP BY status"
).fetchall()
con.close()

analysis = {
    "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "module": "delivery_risk",
    "decision": "不生成 delivery_risk_20261215.json（阻断）",
    "source_file_1214": os.path.join(ROOT, "data", "delivery_risk_20261214.json"),
    "source_file_1214_stats": {
        "as_of": risk14["as_of"],
        "high": len(risk14["high"]), "mid": len(risk14["mid"]), "low_count": risk14["low_count"],
        "top10": len(risk14["top10"]), "in_transit": risk14["in_transit"],
        "reconcile_vs_backend": risk14["reconcile_vs_backend"],
        "by_channel_n": len(risk14["by_channel"]), "by_category_n": len(risk14["by_category"]),
        "auth_table_keys": list(risk14["auth_table"].keys()),
    },
    "db_readonly_baseline": {
        "v37_max_order_date": db_max, "v37_rows": db_rows,
        "dec_status": [{"status": r[0], "cnt": r[1], "amt": r[2]} for r in status_rows],
        "note": "只读 mode=ro 连接；未写库。12-12~12-15 订单状态未取到，92 单是否转完成/已取消不可复核。",
    },
    "refresh_simulation_frozen_statuses": {
        "basis": "沿用 12-11 收盘在途 92 单，仅把账龄基准日从 12-14 推到 12-15，状态/金额/渠道/品类不变",
        "records": len(recs),
        "records_with_score_or_level_change": len(mig),
        "level_transition_counts": trans,
        "migration_detail": mig,
    },
    "rationale": [
        "在途集合本身依赖后台状态，12-12~12-15 的完成/取消流转无新数据可复核；清单中可能混入已关闭订单。",
        "仅账龄 +1 天即有 %d/92 单分数或等级漂移（%s）；按冻结状态重算等级会把可能已关闭的单推成更高风险，形成虚假紧急度。" % (len(mig), json.dumps(trans, ensure_ascii=False)),
        "R1 超期/临近超期规则只应对『仍在途』订单计算；状态未刷新前重算账龄等级即误导，符合任务中『风险等级依赖订单状态则不生成』的阻断条件。",
        "未编造 12-12~12-15 新订单、未编造状态流转；12-14 风险文件继续作为最新留档，不冒充 12-15 当日清单。",
    ],
    "generation_logic_found": {
        "daily_script_in_scripts": "未见每日复用的交付风险生成脚本",
        "one_off_generator": "work/20261214/04/build.py（12-14 一次性，AS_OF=2026-12-14）",
        "copier": "scripts/backfill_20261214.py 第 177-202 行：仅把 staging_delivery.json 拷贝为 data/delivery_risk_20261214.json 并写 Top5 alerts",
    },
}

out = os.path.join(RAW, "risk_refresh_block_analysis_20261215.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(analysis, f, ensure_ascii=False, indent=2)
print("saved:", out)
print("records:", len(recs), "changed:", len(mig), "trans:", trans)
