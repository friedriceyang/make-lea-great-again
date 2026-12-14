# -*- coding: utf-8 -*-
import json, io, sys, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

files = {
    "V2.1_JW": r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\01_原始数据\jw_orders_raw.json",
    "V2.1_JD": r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\01_原始数据\jd_orders_raw.json",
    "NOV_JW": r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数\jw_nov_raw.json",
    "NOV_JD": r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数\jd_nov_raw.json",
}

def probe(obj, depth=0):
    if isinstance(obj, dict):
        keys = list(obj.keys())
        return f"dict keys={keys[:12]}"
    if isinstance(obj, list):
        return f"list len={len(obj)}; first={type(obj[0]).__name__ if obj else 'empty'}"
    return type(obj).__name__

for tag, f in files.items():
    print("=" * 60)
    print(tag, os.path.basename(f), "exists=", os.path.exists(f))
    if not os.path.exists(f):
        continue
    raw = json.load(open(f, encoding="utf-8"))
    print(" top:", probe(raw))
    # 定位列表
    lst = None
    if isinstance(raw, list):
        lst = raw
    elif isinstance(raw, dict):
        for k in ("list", "jdPtradeOrders", "result", "orders", "data"):
            if k in raw and isinstance(raw[k], list):
                lst = raw[k]; break
            if k in raw and isinstance(raw[k], dict):
                for k2 in ("list", "jdPtradeOrders"):
                    if k2 in raw[k] and isinstance(raw[k][k2], list):
                        lst = raw[k][k2]; break
    if lst is None:
        # 递归找第一个大 list
        def find_list(o):
            if isinstance(o, list) and o and isinstance(o[0], dict):
                return o
            if isinstance(o, dict):
                for v in o.values():
                    r = find_list(v)
                    if r: return r
            return None
        lst = find_list(raw)
    if lst:
        print(" rows:", len(lst))
        print(" sample keys:", list(lst[0].keys())[:15])
        # 时间字段探测
        tfield = None
        for cand in ("orderTime", "order_time", "createTime", "originalCreateDate"):
            if cand in lst[0]:
                tfield = cand; break
        if tfield:
            dates = sorted(str(r.get(tfield))[:10] for r in lst if r.get(tfield))
            print(" time field:", tfield, "min=", dates[0], "max=", dates[-1])
            # 月份分布
            from collections import Counter
            mc = Counter(d[:7] for d in dates)
            print(" month dist:", dict(sorted(mc.items())))
        # 金额字段
        for cand in ("orderPrice", "order_price", "amount"):
            if cand in lst[0]:
                vals = [float(r[cand]) for r in lst if r.get(cand) not in (None, "")]
                print(" amt field:", cand, "sum=", round(sum(vals), 2), "n=", len(vals))
                break
    else:
        print(" no list found")
