# -*- coding: utf-8 -*-
"""
04杨炒蛋 · 2026-12-15 交付风险文件生成（基线等级不调整）。
- 底档：data/delivery_risk_20261214.json；高/中/低/Top10/渠道/品类分层原样沿用，不按账龄重算。
- 12-15 双源 0 新单；12 条 12-12~12-14 新单状态未知，仅纳入观察，不并入在途风险分层。
- 92 单在途基线无流转证据，等级一律不改高。
"""
import json, os, sqlite3, datetime

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC14 = os.path.join(ZT, "data", "delivery_risk_20261214.json")
DST = os.path.join(ZT, "data", "delivery_risk_20261215.json")
SRC_ORDERS = os.path.join(ZT, "work", "20261215", "04", "g3_orders_pull_20261215.json")

risk14 = json.load(open(SRC14, encoding="utf-8"))
src = json.load(open(SRC_ORDERS, encoding="utf-8"))

obs = []
for o in src.get("jw_orders", []):
    obs.append({
        "order_code": o["orderCode"], "source": "JW军网",
        "order_date": o["orderTime"][:10], "amount": float(o["price"]),
        "proj": o.get("project") or "", "status": "未知", "risk": "观察待核",
        "note": "12-12~12-14 新入库单；后台流转状态未复核，未计入在途风险分层",
    })
for o in src.get("jd_orders", []):
    obs.append({
        "order_code": o["jdOrderId"], "source": "JD京东",
        "order_date": o.get("orderTimeBJTDate") or o["orderTimeBJT"][:10],
        "amount": float(o["price"]), "proj": o.get("project") or "",
        "status": "未知", "risk": "观察待核",
        "note": "12-12~12-14 新入库单；后台流转状态未复核，未计入在途风险分层",
    })

# 库内只读复核当前基线
con = sqlite3.connect("file:" + os.path.join(ZT, "data", "ops.db") + "?mode=ro", uri=True)
db_max = con.execute("select max(order_date) from v37_orders").fetchone()[0]
db_rows = con.execute("select count(*) from v37_orders").fetchone()[0]
con.close()

out = dict(risk14)  # 原样沿用高/中/低/Top10/渠道/品类/授权表/在途基线
out["as_of"] = "2026-12-15"
out["meta"] = {
    "generated_at": "2026-12-15 11:07:32",
    "source_cutoff": "取数时间 2026-12-15 11:07:32；库内订单截止 2026-12-14；12-15 JW/JD 双源 0 新单",
    "no_new_orders_1215": True,
    "risk_level_unchanged": True,
    "baseline_tier_as_of": "2026-12-14",
    "basis": "沿用 delivery_risk_20261214.json 风险分层；92 单在途状态今日无流转证据，等级不调高；"
             "12 条 12-12~12-14 新单后台状态未复核，仅纳入观察，未并入在途高/中/低分层",
    "db_readonly": {"v37_rows": db_rows, "v37_max_order_date": db_max},
    "observation_count": len(obs),
    "notes": [
        "今日 12-15 无新单，不为凑清单制造账龄漂移或等级虚增。",
        "12-11 收盘在途 92 单是否转完成/已取消，本轮未取到后台新状态，待专项复核后再调整分层。",
        "观察单状态复核完成前，不对外承诺交期、不据此调整风险等级。",
    ],
}
out["observation_new_orders"] = obs

with open(DST, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("saved:", DST)
print("baseline high/mid/low:", len(risk14["high"]), len(risk14["mid"]), risk14["low_count"])
print("observation:", len(obs))
print("db:", db_rows, db_max)
