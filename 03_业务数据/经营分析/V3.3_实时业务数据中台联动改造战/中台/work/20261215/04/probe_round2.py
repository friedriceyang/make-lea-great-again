# -*- coding: utf-8 -*-
# 第二轮最小化只读复验（04杨炒蛋，2026-12-15）：
# 1) 无凭据再探一次 G3 只读鉴权接口；2) 检查本机是否新出现 CDP 调试端口/已登录浏览器会话。
# 不发用户名密码、不发 cookie、不做任何写操作。
import urllib.request, urllib.error, json, ssl, socket, datetime, subprocess, os

BASE = "https://g3-manage.tlwok.com"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            body = r.read(400).decode("utf-8", "replace")
            return {"status": r.status, "body_head": body}
    except urllib.error.HTTPError as e:
        body = e.read(400).decode("utf-8", "replace")
        return {"status": e.code, "body_head": body}
    except Exception as e:
        return {"error": type(e).__name__ + ":" + str(e)}

# 1) 鉴权复验（仅 JW 订单列表一个只读接口，各探一次；不带凭据）
api = {"JW_pageList": get("/apinew/manage/order/pageList?pageNum=1&pageSize=1&salespersonId=110")}

# 2) CDP 端口探测：9222-9230、19222、29222
def port_open(p):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.4)
    try:
        s.connect(("127.0.0.1", p))
        s.close()
        return True
    except Exception:
        return False

ports = {}
for p in list(range(9222, 9231)) + [19222, 29222]:
    if port_open(p):
        ports[str(p)] = True

# 3) 浏览器进程命令行中是否带 remote-debugging-port
procs = []
try:
    out = subprocess.run(
        ["wmic", "process", "where", "name like '%chrome%' or name like '%msedge%' or name like '%webview%'",
         "get", "name,commandline", "/format:list"],
        capture_output=True, text=True, timeout=15)
    blocks = [b.strip() for b in out.stdout.split("\n\n") if b.strip()]
    for b in blocks:
        name = next((ln.split("=", 1)[1] for ln in b.splitlines() if ln.startswith("Name=")), "")
        cmd = next((ln.split("=", 1)[1] for ln in b.splitlines() if ln.startswith("CommandLine=")), "")
        procs.append({"name": name, "cdp_flag": ("--remote-debugging-port" in cmd)})
except Exception as e:
    procs = [{"error": type(e).__name__ + ":" + str(e)}]

result = {
    "captured_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "api_no_session": api,
    "cdp_ports_listening": ports,
    "browser_processes": procs,
    "note": "第二轮复验：无凭据裸请求；未尝试登录、未携带 cookie；若端口/进程列表为空则表示无可用已登录浏览器会话通道。",
}

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "probe_round2_20261215.json")
os.makedirs(os.path.dirname(RAW), exist_ok=True)
with open(RAW, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False, indent=2))
