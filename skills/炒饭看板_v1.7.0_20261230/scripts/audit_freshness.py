#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
炒饭看板 · 中台预检（只读）

读取 ops.db，输出各岗最近写入时间、任务状态分布与数据截止日。
不写任何文件、不回写业务表。

用法:
    python audit_freshness.py --root <中台根> [--json]
    python audit_freshness.py --root <中台根> --warn-days 3 --stale-days 7

退出码:
    0  预检通过（无陈旧岗）
    1  库打不开或关键文件缺失
    2  存在超过 --stale-days 未写入的岗位（提示，非致命）
"""
import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlga_root  # 根目录解析：--root → MLGA_ROOT → .mlga_root → 默认路径

DEFAULT_ROOT = mlga_root.DEFAULT_ROOT

ROLES = ["00杨炒饭", "01杨炒面", "02杨炒粉", "03杨炒饼",
         "04杨炒蛋", "05杨炒锅", "06杨炒勺"]

REQUIRED_FILES = [rel.replace("/", os.sep) for rel in mlga_root.REQUIRED]


def _open_db(db_path):
    uri = "file:%s?mode=ro" % db_path.replace("\\", "/")
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _parse_dt(s):
    if not s:
        return None
    try:
        return datetime.strptime(str(s)[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def _role_of(role):
    return (role or "未知").split("/")[0]


def collect(root):
    db = os.path.join(root, r"data\ops.db")
    missing = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(root, f))]
    if not os.path.isfile(db):
        raise FileNotFoundError("ops.db 不存在: %s" % db)

    conn = _open_db(db)
    today = date.today()
    rows = {}

    # 各岗 audit_log 最新时间与条数（按归并后主责聚合：取 MAX、累加 COUNT，避免联岗覆盖主岗）
    for r in conn.execute("SELECT role, changed_at FROM audit_log"):
        role = _role_of(r["role"])
        rows.setdefault(role, {"last_at": None, "logs": 0})
        rows[role]["logs"] += 1
        prev = _parse_dt(rows[role]["last_at"])
        cur = _parse_dt(r["changed_at"])
        if cur and (prev is None or cur > prev):
            rows[role]["last_at"] = r["changed_at"]

    # 各岗任务状态分布（同主责状态计数累加）
    task_dist = {}
    for r in conn.execute(
            "SELECT role, status, COUNT(*) c FROM agent_tasks GROUP BY role, status"):
        role = _role_of(r["role"])
        task_dist.setdefault(role, {})
        task_dist[role][r["status"]] = task_dist[role].get(r["status"], 0) + r["c"]

    roles_out = []
    for role in ROLES:
        info = rows.get(role, {"last_at": None, "logs": 0})
        dt = _parse_dt(info["last_at"])
        days = (today - dt.date()).days if dt else None
        if days is None:
            level = "未知"
        elif days <= args.warn_days:
            level = "正常"
        elif days <= args.stale_days:
            level = "偏旧"
        else:
            level = "陈旧"
        roles_out.append({
            "role": role,
            "last_at": info["last_at"],
            "days_since": days,
            "level": level,
            "logs": info["logs"],
            "tasks": task_dist.get(role, {}),
        })

    # 数据截止日：v37_orders 最大单日 + audit_log 末条
    v37 = conn.execute(
        "SELECT MAX(order_date) max_date, COUNT(DISTINCT order_code) cnt, "
        "COALESCE(SUM(amount),0) amt FROM v37_orders").fetchone()
    last_log = conn.execute(
        "SELECT log_id, record_id, role, task, changed_at FROM audit_log "
        "ORDER BY log_id DESC LIMIT 1").fetchone()

    cutoff = {
        "v37_max_order_date": v37["max_date"],
        "v37_orders": v37["cnt"],
        "v37_amount": round(v37["amt"] or 0, 2),
        "last_audit": dict(last_log) if last_log else None,
    }
    conn.close()

    return {"missing_files": missing, "roles": roles_out, "cutoff": cutoff}


def print_text(data):
    print("== 中台预检 · 各岗新鲜度 ==")
    hdr = "%-10s %-20s %-6s %-6s %s" % ("岗位", "最近写入", "距今", "条数", "任务状态")
    print(hdr)
    for r in data["roles"]:
        tasks = " ".join("%s:%d" % (k, v) for k, v in sorted(r["tasks"].items()))
        days = "-" if r["days_since"] is None else str(r["days_since"])
        print("%-10s %-20s %-6s %-6s %s" % (
            r["role"], r["last_at"] or "-", days, r["logs"], tasks))
    print("\n== 数据截止日 ==")
    c = data["cutoff"]
    print("v37_orders 最大单日: %s ｜ 订单 %d 笔 ｜ 净额 %.2f 元" % (
        c["v37_max_order_date"], c["v37_orders"], c["v37_amount"]))
    if c["last_audit"]:
        la = c["last_audit"]
        print("audit_log 末条: #%s %s ｜ %s ｜ %s" % (
            la["log_id"], la["record_id"], la["role"], la["changed_at"]))
    if data["missing_files"]:
        print("\n缺失文件:")
        for f in data["missing_files"]:
            print("  - %s" % f)


def main():
    global args
    ap = argparse.ArgumentParser(description="中台看板预检（只读）")
    ap.add_argument("--root", default=None,
                    help="中台根目录（缺省按 MLGA_ROOT → .mlga_root → 默认路径解析）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--warn-days", type=int, default=3, help="偏旧阈值（天）")
    ap.add_argument("--stale-days", type=int, default=7, help="陈旧阈值（天）")
    args = ap.parse_args()

    root = mlga_root.resolve_root(args.root)
    if root != (args.root or ""):
        print("中台根解析为: %s" % root)
    args.root = root

    if not mlga_root.is_mlga_root(root):
        miss = mlga_root.missing_in(root)
        print("错误: 目标目录不是完整中台根: %s" % root, file=sys.stderr)
        for f in miss:
            print("  缺失: %s" % f, file=sys.stderr)
        print("处置: 用 --root 指定正确的中台根，或设置环境变量 MLGA_ROOT / 写入 .mlga_root",
              file=sys.stderr)
        return 1

    try:
        data = collect(args.root)
    except FileNotFoundError as e:
        print("错误: %s" % e, file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_text(data)

    if data["missing_files"]:
        return 1
    if any(r["level"] == "陈旧" for r in data["roles"]):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
