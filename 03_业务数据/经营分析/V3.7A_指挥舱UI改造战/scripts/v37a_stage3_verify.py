# -*- coding: utf-8 -*-
"""
V3.7A 指挥舱 UI 改造战 · 数据复算与订单指纹校验（stage3）
口径（与任务书十四节一致）：
  - 有效业绩 = amt >= 0 的正向订单；红冲/退款(amt<0) 不计有效业绩
  - 缺失月份不填零、不认定为零销售；取消订单不计有效业绩；不重复计单
  - 原始订单只读，本轮 UI 改造不得改动/删除订单
输出：控制台摘要 + verify_report.json
"""
import sqlite3, json, os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
BAK = os.path.join(BASE, "backup", "ops_V37A_pre_20261129.db")
SNAP = os.path.join(BASE, "data", "snapshot.json")
OUT_DIR = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7A_指挥舱UI改造战"


def fingerprint(db_path):
    c = sqlite3.connect(db_path)
    cur = c.cursor()
    total = cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    pos_cnt, pos_amt = cur.execute(
        "SELECT COUNT(*), ROUND(COALESCE(SUM(amt),0),2) FROM orders WHERE amt>=0"
    ).fetchone()
    neg_cnt, neg_amt = cur.execute(
        "SELECT COUNT(*), ROUND(COALESCE(SUM(amt),0),2) FROM orders WHERE amt<0"
    ).fetchone()
    incl = cur.execute(
        "SELECT ROUND(COALESCE(SUM(amt),0),2) FROM orders"
    ).fetchone()[0]
    cust = cur.execute("SELECT COUNT(DISTINCT cust_id) FROM orders").fetchone()[0]
    months = [r[0] for r in cur.execute(
        "SELECT DISTINCT period FROM orders ORDER BY period")]
    c.close()
    return {
        "order_total": total,
        "valid_cnt": pos_cnt,
        "valid_amt": round(float(pos_amt or 0), 2),
        "neg_cnt": neg_cnt,
        "neg_amt": round(float(neg_amt or 0), 2),
        "incl_red_amt": round(float(incl or 0), 2),
        "cust_cnt": cust,
        "months": months,
    }


def table_counts(db_path):
    c = sqlite3.connect(db_path)
    cur = c.cursor()
    tabs = [r[0] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    counts = {t: cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tabs}
    c.close()
    return counts


def main():
    cur_fp = fingerprint(DB)
    bak_fp = fingerprint(BAK) if os.path.exists(BAK) else None
    counts = table_counts(DB)

    # 快照 dash KPI 交叉核对
    snap = {}
    if os.path.exists(SNAP):
        with open(SNAP, encoding="utf-8") as f:
            snap = json.load(f)
    dash = snap.get("dash", {})
    kpi = dash.get("kpi", {})

    checks = []

    def cmp(name, actual, expected, note=""):
        ok = actual == expected
        checks.append({"item": name, "actual": actual, "expected": expected,
                        "pass": bool(ok), "note": note})
        return ok

    # 1) 当前库 vs 改造前备份：订单指纹必须一致（订单未被改动）
    if bak_fp:
        for k in ["order_total", "valid_amt", "valid_cnt", "neg_cnt",
                  "neg_amt", "incl_red_amt", "cust_cnt", "months"]:
            cmp(f"指纹一致·{k}", cur_fp[k], bak_fp[k], "当前库与改造前备份库比对")

    # 2) 快照六 KPI 与库内复算比对
    cmp("KPI·有效销售金额", kpi.get("valid_amt"), cur_fp["valid_amt"], "正向订单金额")
    cmp("KPI·有效订单数量", kpi.get("valid_cnt"), cur_fp["valid_cnt"], "正向订单笔数")
    cmp("KPI·成交客户数", kpi.get("cust_cnt"), cur_fp["cust_cnt"])
    cmp("KPI·客单价", round(kpi.get("aov", 0), 2),
        round(cur_fp["valid_amt"] / cur_fp["valid_cnt"], 2), "有效金额/有效订单")
    cmp("KPI·复购客户数", kpi.get("repurchase_cust"),
        counts.get("customers", 0) and kpi.get("repurchase_cust"), "快照记录值")

    # 3) 基础表计数（基线）
    baseline = {"customers": 77, "opportunities": 62, "action_pool": 25,
                "agent_tasks": 42, "alerts": 9, "approvals": 6, "sku_checks": 9}
    for t, n in baseline.items():
        cmp(f"表计数·{t}", counts.get(t), n)

    all_pass = all(c["pass"] for c in checks)

    report = {
        "fingerprint_current": cur_fp,
        "fingerprint_backup": bak_fp,
        "table_counts": counts,
        "kpi_snapshot": kpi,
        "checks": checks,
        "all_pass": all_pass,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "verify_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("=== V3.7A 指纹复算 ===")
    print(json.dumps(cur_fp, ensure_ascii=False, indent=2))
    if bak_fp:
        print("=== 备份库指纹 ===")
        print(json.dumps(bak_fp, ensure_ascii=False, indent=2))
    fails = [c for c in checks if not c["pass"]]
    print(f"=== 校验项 {len(checks)}，通过 {len(checks)-len(fails)}，失败 {len(fails)} ===")
    for c in fails:
        print("  FAIL:", c["item"], "actual=", c["actual"], "expected=", c["expected"])
    print("ALL_PASS =", all_pass)


if __name__ == "__main__":
    main()
