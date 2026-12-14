# -*- coding: utf-8 -*-
import json, io, sys
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_4月至今订单重算\底稿"

for src in ("jw", "jd"):
    rows = json.load(open(f"{BASE}\\{src}_raw.json", encoding="utf-8"))
    print("=" * 60)
    print(src, "rows=", len(rows))
    print("keys:", list(rows[0].keys()))
    print("sample:", json.dumps(rows[0], ensure_ascii=False))
    st = Counter(str(r.get("state")) for r in rows)
    print("state dist:", dict(st))
    # 金额异常探测
    amts = []
    bad = 0
    for r in rows:
        try:
            amts.append(float(r.get("amt") or 0))
        except Exception:
            bad += 1
    print("amt sum=", round(sum(amts), 2), "nonnum=", bad, "min=", min(amts), "max=", max(amts))
    neg = [r for r in rows if (float(r.get("amt") or 0)) < 0]
    print("neg rows:", len(neg))
