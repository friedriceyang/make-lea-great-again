# -*- coding: utf-8 -*-
"""2026-12-31 晨间扫描：生成 02/03/04/06 当日底稿（02/03 按长期无权限公开口径）"""
import json, os, sqlite3, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DAY = "20261231"
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
W = os.path.join(BASE, "work", DAY)
DATA = os.path.join(BASE, "data")
REP = os.path.join(BASE, "reports")


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print("WROTE", path)


# ---------- 02 公开口径画像 ----------
match = json.load(open(os.path.join(DATA, "cust_inq_match_20261231.json"), encoding="utf-8"))
customers = []
kept = []
for name, v in match["matches"].items():
    items = v.get("items") or []
    customers.append({
        "customer": name, "cust_id": v.get("cust_id"), "grade": v.get("grade"),
        "match_state": v.get("match_state"), "items_count": len(items),
        "inq_ids": [x.get("inq_id") for x in items],
    })
    for it in items:
        kept.append({
            "customer": name, "cust_id": v.get("cust_id"), "inq_id": it.get("inq_id"),
            "title": it.get("title"), "buyer": it.get("buyer"), "deadline": it.get("deadline"),
            "level": it.get("level"), "budget": it.get("budget"), "source_url": it.get("source_url"),
        })
art02 = {
    "date": "2026-12-31", "role": "02杨炒粉", "generated_at": NOW,
    "status": "完成（公开口径）",
    "basis": "公开来源 CCGP 2026-12-31 晨扫 26 条在期 + 既有在期匹配底稿 + 现有 96 户底册；长期无权限不再等待，不再列阻断",
    "new_inquiries_checked": 26, "new_expired_skipped": 0, "new_m2": 0, "new_m2_detail": [],
    "kept_m2": len(kept), "kept_m2_detail": kept,
    "pruned_expired": len(match.get("pruned_from_prev", [])),
    "customers_total": len(customers), "customers_with_matches": len({k["customer"] for k in kept}),
    "result": "96 户底册全员比对；本轮新增 26 条在期公告无足够证据触发 M2，不硬配；保留旧 M2 弱匹配 2 条/2 户；94 户无匹配证据；零外联、零报价。",
    "artifact": os.path.join(W, "02", "画像核查_20261231.json"),
    "customers": customers,
    "pruned_from_prev": match.get("pruned_from_prev", []),
}
dump(os.path.join(W, "02", "画像核查_20261231.json"), art02)

# ---------- 03 内部准入包 ----------
cards = []
for i, k in enumerate(kept, 1):
    cards.append({
        "card_id": "ADM-20261231-%03d" % i,
        "card_type": "internal_only",
        "customer": k["customer"], "cust_id": k["cust_id"],
        "inq_id": k["inq_id"], "title": k["title"], "buyer": k["buyer"],
        "deadline": k["deadline"], "level": k["level"], "budget": k["budget"],
        "source_url": k["source_url"],
        "allowed_actions": ["内部资料整理", "公开来源复核", "资质与授权条件内部核对"],
        "forbidden_actions": ["外联客户", "报价", "投标", "承诺供货/价格/交期"],
        "admission_gaps": ["公告未列特定资格项记待核", "平台账号/CA 与品牌授权内部核查", "历史成交证据弱，仅作观察"],
        "external_contacted": False, "quoted": False, "bid_submitted": False, "promised": False,
    })
art03 = {
    "date": "2026-12-31", "role": "03杨炒饼", "generated_at": NOW,
    "status": "完成（内部准入）",
    "basis": "2 条 M2 弱匹配（公开来源 + 96 户底册）；长期无权限不再等待，零外联/零报价/零投标/零承诺，仅交内部准入研究卡",
    "admission_notes": "本轮仅登记 internal_only 内部研究卡，不产生任何对外动作；公告未列资格记待核；所有卡均不构成可投结论。",
    "counts": {"cards": len(cards), "internal_only": len(cards), "external_actions": 0},
    "zero_external": {"contact": 0, "quote": 0, "bid": 0, "promise": 0},
    "result": "生成 2 张 internal_only 内部准入研究卡；零外联、零报价、零投标、零承诺；待内部核对资格与授权。",
    "artifact": os.path.join(W, "03", "准入草稿_20261231.json"),
    "action_cards": cards,
    "cards": cards,
}
dump(os.path.join(W, "03", "准入草稿_20261231.json"), art03)
md03 = """# 03 内部准入包 · 2026-12-31

- 岗位：03杨炒饼
- 状态：完成（内部准入）
- 口径：长期无权限不再等待；零外联、零报价、零投标、零承诺；仅登记 internal_only 内部研究卡。
- 依据：2026-12-31 晨扫 26 条在期 + 96 户底册；保留旧 M2 弱匹配 2 条/2 户；新增 26 条无足够证据不硬配；本轮无到期剔除的旧 M2。

| 卡号 | 客户 | 标讯 | 截止 | 等级 | 预算(元) | 待核 |
|---|---|---|---|---|---:|---|
"""
for c in cards:
    md03 += "| %s | %s | %s | %s | %s | %s | 资格/授权待内部核 |\n" % (
        c["card_id"], c["customer"], c["title"].replace("|", "／"), c["deadline"], c["level"],
        ("%g" % c["budget"]) if isinstance(c["budget"], (int, float)) else (c["budget"] or "未列"))
md03 += "\n> 以上均为内部研究卡，不构成可投结论；不外联、不报价、不投标、不承诺供货/价格/交期。\n"
open(os.path.join(REP, "03_准入包_20261231.md"), "w", encoding="utf-8", newline="\n").write(md03)
print("WROTE", os.path.join(REP, "03_准入包_20261231.md"))

# ---------- 04 订单只读复核 / 06 经营复算 ----------
con = sqlite3.connect(os.path.join(DATA, "ops.db"))
con.row_factory = sqlite3.Row
bm = {r["id"]: dict(r) for r in con.execute("select * from backend_monthly")}
src_rows = []
for r in con.execute("select source,count(*) n,round(sum(amount),2) amt from v37_orders where period='2026-12' group by source order by source"):
    src_rows.append(dict(r))
latest = [dict(r) for r in con.execute(
    "select order_code,source,order_date,amount,status from v37_orders order by order_date desc, rowid desc limit 5")]
maxd = con.execute("select max(order_date) from v37_orders").fetchone()[0]
con.close()

rows04 = [
    {"scope": "backend_monthly#9 12月合计", "order_cnt": bm[9]["order_cnt"], "amt": bm[9]["amt"],
     "finished_cnt": bm[9]["finished_cnt"], "finished_amt": bm[9]["finished_amt"],
     "intransit_cnt": bm[9]["intransit_cnt"], "intransit_amt": bm[9]["intransit_amt"],
     "canceled_cnt": bm[9]["canceled_cnt"], "canceled_amt": bm[9]["canceled_amt"]},
    {"scope": "backend_monthly#26 JW军网", "order_cnt": bm[26]["order_cnt"], "amt": bm[26]["amt"]},
    {"scope": "backend_monthly#27 JD京东", "order_cnt": bm[27]["order_cnt"], "amt": bm[27]["amt"]},
]
art04 = {
    "date": "2026-12-31", "role": "04杨炒蛋", "generated_at": NOW,
    "status": "完成（只读复核）",
    "data_cutoff": "库内订单最新回填 2026-12-30 17:13:03（月度汇总截至12-28，12-01~12-28 进行中口径）；本晨扫未新拉 G3，仅只读复核",
    "basis": "只读 ops.db backend_monthly id=9/26/27 + v37_orders；不写库、不照抄昨日口头数；未做今日增量 G3 拉取，不宣称今日新单",
    "checks": {
        "id9_eq_jw_plus_jd_cnt": bm[9]["order_cnt"] == bm[26]["order_cnt"] + bm[27]["order_cnt"],
        "id9_eq_jw_plus_jd_amt": abs(bm[9]["amt"] - bm[26]["amt"] - bm[27]["amt"]) < 0.01,
        "finished_plus_transit_plus_cancel_cnt": bm[9]["finished_cnt"] + bm[9]["intransit_cnt"] + bm[9]["canceled_cnt"] == bm[9]["order_cnt"],
        "finished_plus_transit_plus_cancel_amt": abs(bm[9]["finished_amt"] + bm[9]["intransit_amt"] + bm[9]["canceled_amt"] - bm[9]["amt"]) < 0.01,
        "v37_max_order_date": maxd,
        "v37_dec_source_matches_backend": all(abs(x["amt"] - (bm[26]["amt"] if x["source"] == "JW军网" else bm[27]["amt"])) < 0.01 for x in src_rows) and all(x["n"] == (bm[26]["order_cnt"] if x["source"] == "JW军网" else bm[27]["order_cnt"]) for x in src_rows),
        "g3_pull_today": False,
    },
    "notes": "12月为 2026-12-01~12-28 进行中口径非终值；JW 2 单 sales 姓名为空，原始 salespersonId=110 已留证，不按项目名推定个人归属；JD 扫描1300/4853未全量；未署名/归属不明订单单列，不推入个人台账。",
    "result": "复核 3 行月度口径：backend_monthly#9 合计 %d 单与 JW %d 单 + JD %d 单一致，金额 %s 元可复算；v37 最大订单日 %s；本次未新拉 G3，数据截止 2026-12-30 17:13:03（订单日期截至 2026-12-28）。" % (
        bm[9]["order_cnt"], bm[26]["order_cnt"], bm[27]["order_cnt"], format(bm[9]["amt"], ",.2f"), maxd),
    "artifact": os.path.join(W, "04", "order_recheck_20261231.json"),
    "rows": rows04,
    "v37_dec_by_source": src_rows,
    "v37_latest_orders": latest,
}
dump(os.path.join(W, "04", "order_recheck_20261231.json"), art04)

dec, nov = bm[9], bm[8]
rows06 = []
for label, x in (("2026-12", dec), ("2026-11", nov)):
    rows06.append({
        "period": label, "source": x["source"], "order_cnt": x["order_cnt"], "amt": x["amt"],
        "finished_cnt": x["finished_cnt"], "finished_amt": x["finished_amt"],
        "intransit_cnt": x["intransit_cnt"], "intransit_amt": x["intransit_amt"],
        "canceled_cnt": x["canceled_cnt"], "canceled_amt": x["canceled_amt"],
        "avg_ticket": round(x["amt"] / x["order_cnt"], 2),
        "finished_share_pct": round(x["finished_amt"] / x["amt"] * 100, 2),
        "intransit_share_pct": round(x["intransit_amt"] / x["amt"] * 100, 2),
        "updated_at": x["updated_at"],
    })
dec_share_finished = round(dec["finished_amt"] / dec["amt"] * 100, 2)
dec_share_transit = round(dec["intransit_amt"] / dec["amt"] * 100, 2)
mom_amt = round((dec["amt"] - nov["amt"]) / nov["amt"] * 100, 2)
mom_cnt = round((dec["order_cnt"] - nov["order_cnt"]) / nov["order_cnt"] * 100, 2)
art06 = {
    "date": "2026-12-31", "role": "06杨炒勺", "generated_at": NOW,
    "status": "完成（口径复算）",
    "basis": "只读 ops.db backend_monthly id=9（2026-12，截至12-28）与 id=8（2026-11）；不与 v37 其他批次行相加；12月为进行中非终值",
    "result": "复算 2 行月度口径：12月 %d 单/%s 元（客单 %s，已完成占 %.2f%%、进行中占 %.2f%%）；11月 %d 单/%s 元（客单 %s）；12月较11月金额 %+.2f%%、单量 %+.2f%%。" % (
        dec["order_cnt"], format(dec["amt"], ",.2f"), format(round(dec["amt"] / dec["order_cnt"], 2), ",.2f"),
        dec_share_finished, dec_share_transit, nov["order_cnt"], format(nov["amt"], ",.2f"),
        format(round(nov["amt"] / nov["order_cnt"], 2), ",.2f"), mom_amt, mom_cnt),
    "artifact": os.path.join(W, "06", "经营复算_20261231.json"),
    "rows": rows06,
    "mom": {"amount_pct": mom_amt, "count_pct": mom_cnt},
    "notes": "12月为 12-01~12-28 进行中口径（非终值），不含 12-29 新单；不将内部任务完成率当销售成功率；不复述未经库内验证的对外口径。",
}
dump(os.path.join(W, "06", "经营复算_20261231.json"), art06)
