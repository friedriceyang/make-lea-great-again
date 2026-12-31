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
    python audit_screen_up.py --no-http        # 跳过 8899（旧夜城·内部）/8900（销售指挥台 V9.1·对外）探测

退出码:
    0  七岗全部上屏
    3  存在未上屏岗位
    1  环境异常（中台根/库缺失）
"""
from pathlib import Path
import argparse
import json
import os
import re
import sqlite3
import sys
import urllib.request
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.environ.get("MLGA_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROLES = [("00", "杨炒饭"), ("01", "杨炒面"), ("02", "杨炒粉"), ("03", "杨炒饼"),
         ("04", "杨炒蛋"), ("05", "杨炒锅"), ("06", "杨炒勺")]


def mtime(p):
    return datetime.fromtimestamp(os.path.getmtime(p)) if os.path.exists(p) else None


def read_json(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def page_data(path):
    """读取实际注入的 JSON。标题中的括号和同名样式不影响解析。"""
    try:
        html = Path(path).read_text(encoding="utf-8")
        tag = re.search(r'<script\b[^>]*\bid="ncD"[^>]*>', html)
        if tag:
            doc, _ = json.JSONDecoder().raw_decode(html[tag.end():].lstrip())
            if isinstance(doc, dict):
                return doc
    except (ValueError, OSError):
        pass
    return {}


def page_frontier_items(path):
    items = page_data(path).get("frontier")
    return items if isinstance(items, list) else None


def page_frontier_count(path):
    items = page_frontier_items(path)
    return len(items) if items is not None else None


def screen_checks(base, day):
    """仅核查发布文件，直接对比快照和两份 HTML，不推断业务已完成。"""
    root = Path(base)
    snapshot = read_json(root / "nightcity/data/snapshot.json") or {}
    if not isinstance(snapshot, dict):
        snapshot = {}
    pages = [page_data(root / rel) for rel in ("index.html", "nightcity/dist/index.html")]
    source = read_json(root / "nightcity/data/frontier.json")
    if isinstance(source, dict):
        source = source.get("items")
    docs = [snapshot] + pages
    problems = {code: [] for code, _ in ROLES}
    if not isinstance(source, list) or not source or not all(isinstance(x, dict) for x in source):
        problems["01"].append("资讯源缺失或格式异常")
    elif max(str(i.get("time", ""))[:10] for i in source) != day.isoformat():
        problems["01"].append("缺少当日最新资讯")
    elif any(d.get("frontier") != source for d in docs):
        problems["01"].append("首页、夜城或快照的资讯内容与源不一致")
    if any(str(d.get("gen", ""))[:10] != day.isoformat() for d in docs) or any(
            d.get("gen") != snapshot.get("gen") for d in pages):
        problems["05"].append("快照与两个页面的生成时间缺失、跨日或不一致")
    index = root / "index.html"
    if not index.is_file() or 'id="btnEdit"' not in index.read_text(encoding="utf-8", errors="replace"):
        problems["05"].append("根首页缺少编辑入口")
    for code, name in ROLES:
        key = code + name
        def get_row(doc):
            board = doc.get("task_board")
            if not isinstance(board, dict):
                return None
            return board.get(key) or board.get(code)
        row = get_row(snapshot)
        items = row.get("items") if isinstance(row, dict) else None
        if not isinstance(items, list) or not any(
                isinstance(i, dict) and str(i.get("at"))[:10] == day.isoformat()
                and i.get("title") and i.get("status") for i in items):
            problems[code].append("快照中无当日任务卡")
        elif any(get_row(d) != row for d in pages):
            problems[code].append("任务卡与首页或夜城不一致")
    return problems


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

    con = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    logs = {}
    for r in con.execute("SELECT role, COUNT(*) c, MAX(changed_at) m FROM audit_log "
                         "WHERE substr(changed_at,1,10)=? GROUP BY role", (day.isoformat(),)):
        logs[(r["role"] or "").split("/")[0]] = dict(cnt=r["c"], last=r["m"])
    tasks = {}
    tcols = [x[1] for x in con.execute("PRAGMA table_info(agent_tasks)")]
    dates = ["NULLIF("+x+", '')" for x in ("updated_at", "created_at") if x in tcols]
    tdate = "COALESCE(" + ", ".join(dates + ["''"]) + ")" if dates else "''"
    for r in con.execute("SELECT role, status, COUNT(*) c FROM agent_tasks "
                         "WHERE substr(%s,1,10)=? GROUP BY role, status" % tdate, (day.isoformat(),)):
        tasks.setdefault((r["role"] or "").split("/")[0], {})[r["status"]] = r["c"]
    om = con.execute("SELECT MAX(order_date) m, COUNT(*) c FROM v37_orders").fetchone()
    con.close()

    frontier_p = os.path.join(BASE, "nightcity", "data", "frontier.json")
    feasible = read_json(frontier_p, []) or []
    if isinstance(feasible, dict):
        feasible = feasible.get("items", [])
    if not isinstance(feasible, list) or not all(isinstance(x, dict) for x in feasible):
        feasible = []
    f_latest = max((str(x.get("time", "")) for x in feasible), default="")
    f_mtime = mtime(frontier_p)

    ledger_p = os.path.join(BASE, "data", "inquiry_collect_%s.json" % d8)
    snap_p = os.path.join(BASE, "nightcity", "data", "snapshot.json")
    index_p = os.path.join(BASE, "index.html")
    s_mtime, i_mtime = mtime(snap_p), mtime(index_p)
    page_items = page_frontier_items(index_p)
    if page_items and not all(isinstance(x, dict) for x in page_items):
        page_items = None
    page_cnt = len(page_items) if page_items is not None else None
    page_latest = max((str(x.get("time", "")) for x in page_items), default="") if page_items else ""
    http = http_status("http://127.0.0.1:8899/") if do_http else "skip"
    # 8900 = 对外看板「炒炒军团 · 销售指挥台 V9.1」（2026-12-30 起；对外链接由 dashboard_link.py 生成）
    http8900 = http_status("http://127.0.0.1:8900/") if do_http else "skip"

    problems = screen_checks(BASE, day)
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
            if not isinstance(read_json(ledger_p), dict) or not os.path.getsize(ledger_p):
                gate = "未上屏"; note.append("当日标讯台账缺失或格式异常")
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
            if not lg and not today_work and not tk:
                gate = "未上屏"; note.append("当日无写入、无产物")

        if do_http and http != 200 and code == "05":
            problems[code].append("首页服务未返回 HTTP 200")
        if not tk:
            problems[code].append("数据库缺少当日任务卡")
        if problems[code]:
            gate = "未上屏"
            note.extend(problems[code])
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
            "http_8900": http8900,
            "orders_max_date": om["m"],
            "orders_rows": om["c"],
        },
    }


def main():
    ap = argparse.ArgumentParser(description="上屏复查（只读）")
    ap.add_argument("--date", default=None, help="YYYYMMDD，缺省今天")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-http", action="store_true")
    ap.add_argument("--files-only", action="store_true", help="比对快照、资讯与两个页面，不读库，不证明业务验收")
    args = ap.parse_args()
    day = datetime.strptime(args.date, "%Y%m%d").date() if args.date else date.today()

    if args.files_only:
        issues = screen_checks(BASE, day)
        print(json.dumps({"scope":"files-only", "date":day.isoformat(), "issues":issues}, ensure_ascii=False))
        return 3 if any(issues.values()) else 0
    try:
        data = audit(day, do_http=not args.no_http)
    except (FileNotFoundError, sqlite3.Error) as e:
        print("错误：中台库缺失或不可读 %s" % e, file=sys.stderr)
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
        print("资讯 %d 条（最新 %s）｜页面 %s 条｜快照 %s｜首页 %s｜8899(内·夜城) %s｜8900(外·指挥台V9.1) %s" % (
            g["frontier_items"], g["frontier_latest"] or "空", g["page_frontier_items"],
            g["snapshot_mtime"], g["index_mtime"], g["http_8899"], g["http_8900"]))
        print("订单最大单日 %s（%d 行）" % (g["orders_max_date"], g["orders_rows"]))
        bad = [r for r in data["roles"] if r["gate"] != "上屏"]
        print("\n-- 未上屏 %d 岗 --" % len(bad) if bad else "\n-- 七岗全部上屏 --")
        for r in bad:
            print("· %s：%s\n  督办：%s" % (r["role"], r["notes"], r["fix"]))
    return 0 if not [r for r in data["roles"] if r["gate"] != "上屏"] else 3


if __name__ == "__main__":
    sys.exit(main())
