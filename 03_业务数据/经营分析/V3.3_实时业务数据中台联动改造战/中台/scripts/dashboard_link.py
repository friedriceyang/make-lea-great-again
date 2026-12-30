#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
看板链接唯一出口（dashboard_link.py · 2026-12-30 新增，只读）

背景（2026-12-30 17:20 事故）：
  中台看板已升级为「炒炒军团 · 销售指挥台 V9.1」（:8900，D:\\MLGA\\lea-command），
  但企微经营简报仍写着旧夜之城 :8899 与已失效的旧局域网 IP 192.168.35.84，
  原因是链接靠手写、没有统一出口与发送前闸门。

口径（2026-12-30 起）：
  对外唯一可写链接 = 炒炒军团销售指挥台 V9.1
      本机   http://127.0.0.1:8900/
      局域网 http://<本机当前以太网 IPv4>:8900/
  内部自动化验收 = 旧夜之城 V3.4 http://127.0.0.1:8899/（中台根 serve.py）
      —— 只给 audit_screen_up.py / verify_nightcity.py 等内部脚本用，
         不得出现在群消息、简报、对外汇报里。

用法：
  python dashboard_link.py                 # 探测并打印可直接粘贴的「中台看板：…」一行
  python dashboard_link.py --json          # 机读结果
  python dashboard_link.py --sync          # 先跑 D:\\MLGA\\lea-command\\sync_dashboard.ps1 -Force 再探测
  python dashboard_link.py --check <txt>   # 发送前闸门：校验消息文本里的看板链接

退出码：
  0  链接有效 / --check 通过
  2  链接无效 / 指挥台不可达 / 页面落后于快照 / --check 不通过
  1  环境异常（找不到中台根或部署目录）
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DEFAULT_ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DEPLOY_DIR = r"D:\MLGA\lea-command"
PUBLIC_HTML = os.path.join(DEPLOY_DIR, "public", "index.html")
SYNC_PS1 = os.path.join(DEPLOY_DIR, "sync_dashboard.ps1")
SNAPSHOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity\data\snapshot.json"

PUBLIC_PORT = 8900          # 销售指挥台 V9.1（对外唯一）
INTERNAL_PORT = 8899        # 旧夜之城 V3.4（仅内部自动化验收）
PUBLIC_TITLE_KEY = "销售指挥台"
BANNED_IN_TEXT = ("8899",)  # 对外文本里出现即判不通过

URL_RE = re.compile(r"https?://([A-Za-z0-9\.\-]+|\[[0-9a-fA-F:]+\])(?::(\d+))?")


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def detect_lan_ip() -> str | None:
    """取走默认路由那块网卡的 IPv4；不真的发包。"""
    ip = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
        finally:
            s.close()
    except Exception:
        ip = None
    if ip and ip.startswith("127."):
        ip = None
    if not ip:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            ip = None
    return ip


def fetch(url: str, timeout: float = 4.0) -> tuple[int | None, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "dashboard-link/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", errors="replace")
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return None, ""


def title_of(html: str) -> str:
    m = re.search(r"<title>(.*?)</title>", html, flags=re.S | re.I)
    return (m.group(1).strip() if m else "")[:80]


def probe(port: int, lan_ip: str | None) -> dict:
    """探测本机与局域网两个入口。"""
    out = {"port": port, "lan_ip": lan_ip, "local": {}, "lan": {}}
    st, body = fetch("http://127.0.0.1:%d/" % port)
    out["local"] = {
        "url": "http://127.0.0.1:%d/" % port,
        "status": st,
        "ok": st == 200 and PUBLIC_TITLE_KEY in title_of(body) if port == PUBLIC_PORT else st == 200,
        "title": title_of(body),
        "bytes": len(body.encode("utf-8")) if body else 0,
    }
    if lan_ip:
        st2, body2 = fetch("http://%s:%d/" % (lan_ip, port))
        out["lan"] = {
            "url": "http://%s:%d/" % (lan_ip, port),
            "status": st2,
            "ok": st2 == 200 and PUBLIC_TITLE_KEY in title_of(body2) if port == PUBLIC_PORT else st2 == 200,
            "title": title_of(body2),
            "bytes": len(body2.encode("utf-8")) if body2 else 0,
        }
    return out


def freshness() -> dict:
    """指挥台页面是否不早于最新快照。"""
    out = {"public_html": PUBLIC_HTML, "snapshot": SNAPSHOT,
           "public_mtime": None, "snapshot_mtime": None, "fresh": None}
    try:
        out["public_mtime"] = datetime.fromtimestamp(os.path.getmtime(PUBLIC_HTML)).strftime("%Y-%m-%d %H:%M:%S")
    except OSError:
        pass
    try:
        out["snapshot_mtime"] = datetime.fromtimestamp(os.path.getmtime(SNAPSHOT)).strftime("%Y-%m-%d %H:%M:%S")
    except OSError:
        pass
    if out["public_mtime"] and out["snapshot_mtime"]:
        out["fresh"] = os.path.getmtime(PUBLIC_HTML) >= os.path.getmtime(SNAPSHOT)
    return out


def run_sync() -> int:
    if not os.path.isfile(SYNC_PS1):
        print("找不到同步脚本：%s" % SYNC_PS1, file=sys.stderr)
        return 1
    exe = "powershell"
    try:
        p = subprocess.run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", SYNC_PS1, "-Force"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except Exception as e:  # noqa: BLE001
        print("调用 sync_dashboard.ps1 失败：%s" % e, file=sys.stderr)
        return 1
    if p.stdout.strip():
        print(p.stdout.strip())
    if p.returncode != 0 and p.stderr.strip():
        print(p.stderr.strip()[:500], file=sys.stderr)
    return p.returncode


def build_link_line(lan_ip: str | None, port: int = PUBLIC_PORT) -> str:
    local = "http://127.0.0.1:%d/" % port
    if lan_ip:
        return "中台看板（炒炒军团销售指挥台 V9.1）：%s ｜ 局域网 http://%s:%d/" % (local, lan_ip, port)
    return "中台看板（炒炒军团销售指挥台 V9.1）：%s（未探测到局域网 IP）" % local


def evaluate(lan_ip: str | None, port: int = PUBLIC_PORT) -> dict:
    p = probe(port, lan_ip)
    fr = freshness()
    problems = []
    if not p["local"].get("ok"):
        problems.append("本机入口 %s 不可达或标题不是销售指挥台（status=%s）" % (p["local"]["url"], p["local"]["status"]))
    if not p["lan"].get("ok"):
        problems.append("局域网入口 %s 不可达或标题不是销售指挥台（status=%s）" % (p["lan"].get("url"), p["lan"].get("status")))
    if fr["fresh"] is False:
        problems.append("指挥台页面(%s) 早于最新快照(%s)，需先 sync_dashboard.ps1 -Force" % (fr["public_mtime"], fr["snapshot_mtime"]))
    return {
        "checked_at": now_str(),
        "lan_ip": lan_ip,
        "probe": p,
        "freshness": fr,
        "line": build_link_line(lan_ip, port),
        "ok": not problems,
        "problems": problems,
    }


def check_text(path: str, lan_ip: str | None, port: int = PUBLIC_PORT) -> list[str]:
    """发送前闸门：文本里不得出现 8899、不得出现非当前 IP 的看板链接、须含可达的 8900 链接。"""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    problems = []
    for bad in BANNED_IN_TEXT:
        if bad in text:
            problems.append("文本出现 %s（旧夜之城仅内部自动化验收用，不得对外发送）" % bad)
    urls = [(m.group(1), m.group(2)) for m in URL_RE.finditer(text)]
    dash_urls = [(h, p_) for h, p_ in urls if p_ and p_.isdigit()]
    ok_ports = {str(port)}
    for host, prt in dash_urls:
        if prt not in ok_ports:
            problems.append("文本含非指挥台端口链接：http://%s:%s" % (host, prt))
        elif host not in ("127.0.0.1", "localhost", lan_ip):
            problems.append("文本含过期/未知主机链接：http://%s:%s（本机当前局域网 IP=%s）" % (host, prt, lan_ip))
    need_link = ("中台看板" in text) or ("看板" in text and "http" in text)
    if need_link and not any(prt == str(port) and host in ("127.0.0.1", "localhost", lan_ip) for host, prt in dash_urls):
        problems.append("文本提到看板但缺少可用的指挥台链接（http://127.0.0.1:%d/ ｜ http://%s:%d/）" % (port, lan_ip, port))
    if not problems:
        ev = evaluate(lan_ip, port)
        if not ev["ok"]:
            problems.extend(ev["problems"])
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="看板链接唯一出口与发送前闸门（只读）")
    ap.add_argument("--check", metavar="TXT", help="校验消息文本文件里的看板链接，不通过返回 2")
    ap.add_argument("--json", action="store_true", help="输出机读 JSON")
    ap.add_argument("--sync", action="store_true", help="先跑 sync_dashboard.ps1 -Force 再探测")
    ap.add_argument("--port", type=int, default=PUBLIC_PORT)
    args = ap.parse_args()

    if not os.path.isdir(DEPLOY_DIR):
        print("环境异常：找不到指挥台部署目录 %s" % DEPLOY_DIR, file=sys.stderr)
        return 1
    if args.sync:
        rc = run_sync()
        if rc != 0:
            print("同步指挥台失败，退出码 %d" % rc, file=sys.stderr)
            return 2

    lan_ip = detect_lan_ip()

    if args.check:
        if not os.path.isfile(args.check):
            print("找不到待检文本：%s" % args.check, file=sys.stderr)
            return 1
        problems = check_text(args.check, lan_ip, args.port)
        if problems:
            print("FAIL 看板链接闸门未通过（禁止发送）：")
            for x in problems:
                print("  - " + x)
            print("  正确写法：" + build_link_line(lan_ip, args.port))
            return 2
        print("PASS 看板链接有效：" + build_link_line(lan_ip, args.port))
        return 0

    ev = evaluate(lan_ip, args.port)
    if args.json:
        print(json.dumps(ev, ensure_ascii=False, indent=2))
    else:
        print(ev["line"])
        if not ev["ok"]:
            for x in ev["problems"]:
                print("  ! " + x, file=sys.stderr)
    return 0 if ev["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
