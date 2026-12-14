#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
炒饭看板 · 环境自检（doctor）

一条命令判断「这台机器 / 这个 agent 能不能跑中台看板」：
中台根是否可解析、必备文件是否齐全、ops.db 是否可读、模板占位符是否在、
Python 版本是否够、8899 服务是否在跑、开机自启是否已装。

只读：不写业务库、不改台账、不动看板产物。

用法:
    python doctor.py                     # 全量自检
    python doctor.py --root <中台根>      # 指定中台根
    python doctor.py --json              # 机器可读

退出码: 0 全部通过；1 有致命项未通过（致命项标 FAIL）
"""
import argparse
import json
import os
import socket
import sqlite3
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlga_root

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"


def _check_port(port=8899, host="127.0.0.1", timeout=3):
    """返回 (是否已监听, HTTP 状态码或 None, 响应字节数)"""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError:
        return False, None, 0
    try:
        with urllib.request.urlopen("http://%s:%d/" % (host, port), timeout=timeout) as r:
            body = r.read()
            return True, r.status, len(body)
    except Exception:
        return True, None, 0


def _autostart_state():
    """检查启动文件夹里是否已放启动项。"""
    startup = os.path.join(os.environ.get("APPDATA", ""),
                           r"Microsoft\Windows\Start Menu\Programs\Startup")
    hits = []
    if os.path.isdir(startup):
        for f in os.listdir(startup):
            if f.startswith("MLGA") or "中台看板" in f:
                hits.append(os.path.join(startup, f))
    return hits


def run_checks(root):
    rows = []

    def add(name, status, detail):
        rows.append({"item": name, "status": status, "detail": detail})

    env = mlga_root.describe_env()
    add("运行平台", PASS, "%s / python %s" % (env["platform"], env["python_version"]))
    py_ok = sys.version_info[:2] >= (3, 8)
    add("Python 版本", PASS if py_ok else FAIL,
        "%s（需 ≥3.8）" % env["python_version"])

    # 中台根
    if mlga_root.is_mlga_root(root):
        add("中台根", PASS, root)
    else:
        miss = mlga_root.missing_in(root)
        add("中台根", FAIL, "%s 缺失 %d 项: %s" % (root, len(miss), ", ".join(miss[:3])))
        return rows, env

    # 台账刷新与报告脚本（daily 流水线）
    pipeline = ["scripts/refresh_inquiry_daily.py", "scripts/render_report_html.py",
                "scripts/make_shaimian_daily.py", "serve.py"]
    miss = [p for p in pipeline
            if not os.path.isfile(os.path.join(root, p.replace("/", os.sep)))]
    add("流水线脚本", PASS if not miss else WARN,
        "齐全" if not miss else "缺: " + ", ".join(miss))

    # ops.db
    db = os.path.join(root, "data", "ops.db")
    try:
        conn = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        conn.row_factory = sqlite3.Row
        tbl = conn.execute("SELECT COUNT(*) c FROM sqlite_master WHERE type='table'").fetchone()["c"]
        last = conn.execute("SELECT changed_at FROM audit_log ORDER BY log_id DESC LIMIT 1").fetchone()
        v37 = conn.execute("SELECT MAX(order_date) d FROM v37_orders").fetchone()["d"]
        conn.close()
        add("ops.db 可读", PASS, "%d 张表 ｜ audit_log 末条 %s ｜ v37 最大单日 %s"
            % (tbl, last["changed_at"] if last else "无", v37 or "无"))
    except Exception as e:
        add("ops.db 可读", FAIL, "%s: %s" % (type(e).__name__, e))

    # 模板占位符
    tpl = os.path.join(root, r"nightcity\src\template.html")
    try:
        text = open(tpl, encoding="utf-8").read()
        miss = [p for p in ("__D__", "__FY__", "__MAP__") if p not in text]
        add("模板占位符", PASS if not miss else FAIL,
            "三占位符齐全" if not miss else "缺 " + ", ".join(miss))
    except OSError as e:
        add("模板占位符", FAIL, str(e))

    # 看板产物（可选）
    dist = os.path.join(root, r"nightcity\dist\index.html")
    add("看板产物", PASS if os.path.isfile(dist) else WARN,
        ("%d B" % os.path.getsize(dist)) if os.path.isfile(dist) else "未构建（首次需跑一次 refresh）")

    # 端口
    listening, status, size = _check_port()
    if listening and status:
        add("8899 服务", PASS, "HTTP %s ｜ %d B" % (status, size))
    elif listening:
        add("8899 服务", WARN, "端口已占用但未返回正常 HTTP（可能被其他进程占用）")
    else:
        add("8899 服务", WARN, "未启动（可执行 scripts/serve_launch.ps1 或 install 自启）")

    # 自启
    hits = _autostart_state()
    add("开机自启", PASS if hits else WARN,
        os.path.basename(hits[0]) if hits else "未安装（执行 scripts/autostart.ps1 -Action install）")

    # Git（可选，跨平台可能没有）：从根逐级向上找 .git
    gitroot = ""
    cur = os.path.dirname(root)
    for _ in range(6):
        if os.path.isdir(os.path.join(cur, ".git")):
            gitroot = cur
            break
        cur = os.path.dirname(cur) or ""
        if not cur:
            break
    add("Git 仓库", PASS if gitroot else WARN,
        gitroot if gitroot else "非 Git 工作区（仅影响提交留痕）")

    return rows, env


def main():
    ap = argparse.ArgumentParser(description="炒饭看板环境自检")
    ap.add_argument("--root", default=None, help="中台根（缺省自动解析）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    root = mlga_root.resolve_root(args.root)
    rows, env = run_checks(root)

    if args.json:
        print(json.dumps({"env": env, "root": root, "checks": rows}, ensure_ascii=False, indent=2))
    else:
        print("== 炒饭看板 · 环境自检 ==")
        print("中台根: %s" % root)
        print("%-14s %-5s %s" % ("项目", "状态", "详情"))
        for r in rows:
            print("%-14s %-5s %s" % (r["item"], r["status"], r["detail"]))
        bad = [r for r in rows if r["status"] == FAIL]
        print("\n结论: %s" % ("可运行" if not bad else "有 %d 项致命问题，见上" % len(bad)))
        if bad:
            print("处置: 补 --root/MLGA_ROOT/.mlga_root 指向正确中台；缺文件则整体拷贝中台目录")

    return 0 if not any(r["status"] == FAIL for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
