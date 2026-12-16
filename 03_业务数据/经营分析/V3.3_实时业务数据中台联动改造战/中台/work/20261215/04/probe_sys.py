# -*- coding: utf-8 -*-
import subprocess, json, socket, sys

out = {}

# 1) 浏览器/自动化进程
try:
    tl = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=30)
    rows = []
    for line in tl.stdout.splitlines():
        low = line.lower()
        if any(k in low for k in ("chrome", "msedge", "edge", "firefox", "aha", "doubao", "playwright", "node")):
            rows.append(line)
    out["browser_processes"] = rows[:40]
except Exception as e:
    out["browser_processes_err"] = type(e).__name__ + ":" + str(e)

# 2) 常见 CDP 调试端口
open_ports = []
for port in list(range(9222, 9231)) + [19222, 29222]:
    try:
        s = socket.create_connection(("127.0.0.1", port), timeout=1)
        s.close()
        open_ports.append(port)
    except Exception:
        pass
out["cdp_open_ports"] = open_ports

# 3) Python 库可用性
for mod in ("requests", "websocket", "playwright", "selenium", "httpx"):
    try:
        __import__(mod)
        out["mod_" + mod] = True
    except Exception:
        out["mod_" + mod] = False

print(json.dumps(out, ensure_ascii=False, indent=2))
