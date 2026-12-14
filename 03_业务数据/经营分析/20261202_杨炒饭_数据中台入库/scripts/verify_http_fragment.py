# -*- coding: utf-8 -*-
"""HTTP 证据：拉取线上 snapshot.json / data.js，抽取 12 月新增数据片段并落盘。"""
import json, urllib.request, sys, io, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = "http://127.0.0.1:8899"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\中台看板HTTP验证_20261202.txt"

def get(path):
    with urllib.request.urlopen(BASE + path, timeout=6) as r:
        return r.status, r.read()

lines = [f"HTTP 验证时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ""]

for path in ["/", "/data/data.js", "/data/snapshot.json"]:
    code, body = get(path)
    lines.append(f"GET {path} -> HTTP {code}, {len(body)} bytes")

code, body = get("/data/snapshot.json")
d = json.loads(body.decode("utf-8"))

lines.append("\n=== v37_summary.monthly（按订单号去重，页面财年画像读取） ===")
for m in d["v37_summary"]["monthly"]:
    lines.append(json.dumps(m, ensure_ascii=False))

dec = [m for m in d["v37_summary"]["monthly"] if m["period"] == "2026-12"]
lines.append("\n2026-12 v37_summary: " + json.dumps(dec, ensure_ascii=False))

lines.append("\n=== backend.channels（含本次独立标记批次行） ===")
for ch in d["backend"]["channels"]:
    lines.append(json.dumps(ch, ensure_ascii=False))

lines.append("\n=== backend.monthly（旧快照合计口径，未被覆盖） ===")
for m in d["backend"]["monthly"]:
    lines.append(json.dumps(m, ensure_ascii=False))

# data.js 内关键字检查
_, js = get("/data/data.js")
js_txt = js.decode("utf-8")
for token in ["151454.96", "47976.03", "103478.93", "杨帆补齐20261202", "进行中·非终值"]:
    lines.append(f"data.js 含 '{token}': {token in js_txt}")

text = "\n".join(lines)
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("\nHTTP 证据文件:", OUT)
