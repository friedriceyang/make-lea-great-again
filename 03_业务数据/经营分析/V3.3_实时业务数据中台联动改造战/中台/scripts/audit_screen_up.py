#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上屏复查（00 杨炒饭 · 每日定时任务收尾后必跑，只读）

目的：定时任务跑完后，逐岗核对"活干完 → 数据上屏"是否真的成了，
列出谁没上屏，并给出督办命令。发现只改源文件没重建、或只重建没回写下游，
一律记为「未上屏」，不得当已完成。

用法:
    python audit_screen_up.py                  # 今天
    python audit_screen_up.py --date 20261215
    python audit_screen_up.py --json
    python audit_screen_up.py --no-http        # 跳过 8899 探测

退出码:
    0  七岗全部上屏
    3  存在未上屏岗位
    1  环境异常（中台根/库缺失）
"""
import argparse
import json
import os
import re
import sqlite3
import sys
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLES = [("00", "杨炒饭"), ("01", "杨炒面"), ("02", "杨炒粉"), ("03", "杨炒饼"),
         ("04", "杨炒蛋"), ("05", "杨炒锅"), ("06", "杨炒勺")]


def mtime(p):
    return datetime.fromtimestamp(os.path.getmtime(p)) if os.path.exists(p) else None


def read_json(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return default


def page_frontier_items(index_html):
    """从 index.html 内嵌 JSON 抽 frontier 数组（前端按数组顺序全量渲染）。"""
    if not os.path.exists(index_html):
        return None
    h = open(index_html, encoding="utf-8", errors="ignore").read()
    i = h.find('"frontier":[')
    if i < 0:
        i = h.find("frontier:[")
    if i < 0:
        return None
    j = h.find("[", i)
    depth = 0
    for k in range(j, len(h)):
        if h[k] == "[":
            depth += 1
        elif h[k] == "]":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(h[j:k + 1])
                except Exception:
                    return None
    return None


def page_frontier_count(index_html):
    arr = page_frontier_items(index_html)
    return len(arr) if arr is not None else None


def http_status(url, timeout=4):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "mlga-audit"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except Exception as e:
        return "ERR:%s" % str(e)[:40]


def audit(day, do_http=True):
    d8 = day.strftime("%Y%m%d")
    db = os.path.join(BASE, "data", "ops.db")
    if not os.path.isfile(db):
        raise FileNotFoundError(db)

    con = sqlite3.connect("file:" + db.replace("\\", "/") + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    logs = {}
    for r in con.execute("SELECT role, COUNT(*) c, MAX(changed_at) m FROM audit_log "
                         "WHERE substr(changed_at,1,10)=? GROUP BY role", (day.isoformat(),)):
        logs[(r["role"] or "").split("/")[0]] = dict(cnt=r["c"], last=r["m"])
    tasks = {}
    tcols = [x[1] for x in con.execute("PRAGMA table_info(agent_tasks)")]
    tdate = "COALESCE(created_at, updated_at, '')" if "created_at" in tcols or "updated_at" in tcols else "''"
    for r in con.execute("SELECT role, status, COUNT(*) c FROM agent_tasks "
                         "WHERE substr(%s,1,10)=? GROUP BY role, status" % tdate, (day.isoformat(),)):
        tasks.setdefault((r["role"] or "").split("/")[0], {})[r["status"]] = r["c"]
    om = con.execute("SELECT MAX(order_date) m, COUNT(*) c FROM v37_orders").fetchone()
    con.close()

    frontier_p = os.path.join(BASE, "nightcity", "data", "frontier.json")
    feasible = read_json(frontier_p, []) or []
    if isinstance(feasible, dict):
        feasible = feasible.get("items", [])
    f_latest = max((str(x.get("time", "")) for x in feasible), default="")
    f_mtime = mtime(frontier_p)

    ledger_p = os.path.join(BASE, "data", "inquiry_collect_%s.json" % d8)
    snap_p = os.path.join(BASE, "nightcity", "data", "snapshot.json")
    index_p = os.path.join(BASE, "index.html")
    s_mtime, i_mtime = mtime(snap_p), mtime(index_p)
    page_items = page_frontier_items(index_p)
    page_cnt = len(page_items) if page_items is not None else None
    page_latest = max((str(x.get("time", "")) for x in page_items), default="") if page_items else ""
    http = http_status("http://127.0.0.1:8899/") if do_http else "skip"

    rows = []
    for code, name in ROLES:
        role_key = code + name
        gate, note, fix = "上屏", [], ""
        today_work = [os.path.join(BASE, "work", d8, code, f)
                      for f in (os.listdir(os.path.join(BASE, "work", d8, code))
                                if os.path.isdir(os.path.join(BASE, "work", d8, code)) else [])
                      if f.lower().endswith((".md", ".csv", ".json"))]
        lg = logs.get(role_key) or logs.get(code)
        tk = tasks.get(role_key) or tasks.get(code) or {}

        if code == "01":
            if not os.path.exists(ledger_p):
                gate = "未上屏"; note.append("当日标讯台账缺失")
            if not (f_mtime and f_mtime.date() == day):
                gate = "未上屏"; note.append("frontier.json 未回写（最近 %s）" %
                                             (f_mtime.strftime("%m-%d %H:%M") if f_mtime else "无"))
            if f_latest[:10] != day.isoformat():
                gate = "未上屏"; note.append("资讯最新 %s，非当日" % (f_latest or "空"))
            if page_cnt is not None and page_cnt != len(feasible):
                gate = "未上屏"; note.append("页面 %s 条 ≠ 源 %d 条（改了源没重建）" % (page_cnt, len(feasible)))
            if page_items is not None and feasible and page_latest != f_latest:
                gate = "未上屏"; note.append("页面最新 %s ≠ 源最新 %s（最新条未上屏）" % (page_latest or "空", f_latest or "空"))
        elif code == "05":
            if not (s_mtime and s_mtime.date() == day):
                gate = "未上屏"; note.append("快照未在当日重建")
            if not (i_mtime and s_mtime and i_mtime >= s_mtime):
                gate = "未上屏"; note.append("index.html 早于快照")
        elif code == "04":
            prev_bd = day - timedelta(days=1)
            while prev_bd.weekday() >= 5:
                prev_bd -= timedelta(days=1)
            if not om["m"] or om["m"] < prev_bd.isoformat():
                gate = "未上屏"; note.append("订单截止 %s（未取到上一工作日 %s 及以后）" % (om["m"] or "空", prev_bd.isoformat()))
        else:
            if not lg and not today_work:
                gate = "未上屏"; note.append("当日无写入、无产物")

        if lg:
            note.append("audit_log %d 条" % lg["cnt"])
        if today_work:
            note.append("产物 %d 个" % len(today_work))
        if tk:
            note.append("任务卡 " + "/".join("%s%d" % (k, v) for k, v in sorted(tk.items())))
        if gate == "未上屏":
            fix = 'python "%s" --role %s --title "<动作+数量>" --result "<产物路径>"' % (
                os.path.join(BASE, "scripts", "publish_role.py"), code)
        rows.append({"role": role_key, "gate": gate, "notes": "；".join(note), "fix": fix})

    return {
        "date": day.isoformat(),
        "roles": rows,
        "globals": {
            "frontier_items": len(feasible),
            "frontier_latest": f_latest,
            "frontier_mtime": f_mtime.strftime("%Y-%m-%d %H:%M:%S") if f_mtime else None,
            "page_frontier_items": page_cnt,
            "page_frontier_latest": page_latest,
            "snapshot_mtime": s_mtime.strftime("%Y-%m-%d %H:%M:%S") if s_mtime else None,
            "index_mtime": i_mtime.strftime("%Y-%m-%d %H:%M:%S") if i_mtime else None,
            "http_8899": http,
            "orders_max_date": om["m"],
            "orders_rows": om["c"],
        },
    }


def main():
    ap = argparse.ArgumentParser(description="上屏复查（只读）")
    ap.add_argument("--date", default=None, help="YYYYMMDD，缺省今天")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-http", action="store_true")
    args = ap.parse_args()
    day = datetime.strptime(args.date, "%Y%m%d").date() if args.date else date.today()

    try:
        data = audit(day, do_http=not args.no_http)
    except FileNotFoundError as e:
        print("错误：中台库缺失 %s" % e, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("== 上屏复查 · %s ==" % data["date"])
        print("%-10s %-6s %s" % ("岗位", "结论", "证据/缺口"))
        for r in data["roles"]:
            print("%-10s %-6s %s" % (r["role"], r["gate"], r["notes"]))
        g = data["globals"]
        print("\n-- 全局 --")
        print("资讯 %d 条（最新 %s）｜页面 %s 条｜快照 %s｜首页 %s｜8899 %s" % (
            g["frontier_items"], g["frontier_latest"] or "空", g["page_frontier_items"],
            g["snapshot_mtime"], g["index_mtime"], g["http_8899"]))
        print("订单最大单日 %s（%d 行）" % (g["orders_max_date"], g["orders_rows"]))
        bad = [r for r in data["roles"] if r["gate"] != "上屏"]
        print("\n-- 未上屏 %d 岗 --" % len(bad) if bad else "\n-- 七岗全部上屏 --")
        for r in bad:
            print("· %s：%s\n  督办：%s" % (r["role"], r["notes"], r["fix"]))
    return 0 if not [r for r in data["roles"] if r["gate"] != "上屏"] else 3


if __name__ == "__main__":
    sys.exit(main())