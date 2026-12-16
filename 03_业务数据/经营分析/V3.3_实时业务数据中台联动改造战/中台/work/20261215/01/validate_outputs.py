# -*- coding: utf-8 -*-
# 校验交付 JSON 可解析、字段齐全；列出交付目录。
import json, sys, os, glob

sys.stdout.reconfigure(encoding="utf-8")
ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
D = os.path.join(ZT, "work", "20261215", "01")

jp = os.path.join(D, "node_verification_20261215.json")
mp = os.path.join(D, "临近节点核验_20261215.md")

obj = json.load(open(jp, encoding="utf-8"))
print("JSON OK, nodes:", len(obj["nodes"]))
required = ["project", "ledger_id", "official_url", "verify_time", "original_key_clauses", "verdict", "unknown_items"]
for n in obj["nodes"]:
    missing = [k for k in required if k not in n]
    print("-", n["ledger_id"][:40], "missing:", missing or "none", "| investable:", n["verdict"]["investable"])

for p in sorted(glob.glob(os.path.join(D, "*"))):
    print(os.path.basename(p), os.path.getsize(p), "B")

print("MD exists:", os.path.exists(mp), os.path.getsize(mp) if os.path.exists(mp) else 0, "B")
