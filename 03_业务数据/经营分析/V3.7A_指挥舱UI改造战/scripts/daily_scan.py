# -*- coding: utf-8 -*-
"""每日主动经营扫描 · 只读数据导出（不修改任何原始数据）。
输出 JSON 供七岗分析；口径：事实分层，不把历史记录推断为当前需求。"""
import sqlite3, json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7A_指挥舱UI改造战\daily_scan.json"

def main():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}

    def rows(table):
        return [dict(r) for r in con.execute(f"SELECT * FROM {table}")]

    data = {"counts": counts}
    for t in ["customers", "opportunities", "action_pool", "agent_tasks",
              "alerts", "approvals", "sku_checks", "product_stats",
              "category_month", "customer_structure"]:
        if t in counts:
            data[t] = rows(t)

    # 订单指纹（只读复核）
    data["order_fp"] = {
        "total": con.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "pos_cnt": con.execute("SELECT COUNT(*) FROM orders WHERE amt>=0").fetchone()[0],
        "pos_amt": round(con.execute("SELECT COALESCE(SUM(amt),0) FROM orders WHERE amt>=0").fetchone()[0], 2),
        "neg_cnt": con.execute("SELECT COUNT(*) FROM orders WHERE amt<0").fetchone()[0],
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("tables:", len(tables), "counts:", counts)
    print("order_fp:", data["order_fp"])
    con.close()

if __name__ == "__main__":
    main()
