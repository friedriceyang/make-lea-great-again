# -*- coding: utf-8 -*-
import csv, os, json, collections, re

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\分析成果"
OUT = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"

def load(name):
    with open(os.path.join(BASE, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

strat = {r["客户编码"]: r for r in load("精准销售策略库.csv")}
prof = {r["客户编码"]: r for r in load("客户画像库.csv")}
ops = {r["客户编码"]: r for r in load("客户经营作战清单.csv")}
card = {r["客户编码"]: r for r in load("客户行动卡.csv")}

def num(s):
    try: return float(str(s).replace(",", "").strip())
    except Exception: return 0.0

# channel (品类) aggregation from 产品结构
chan = collections.Counter()
chan_cust = collections.defaultdict(set)
unparsed = []
for code, r in prof.items():
    s = r.get("产品结构", "")
    parts = [p.strip() for p in re.split(r"[；;]", s) if p.strip()]
    for p in parts:
        m = re.match(r"^(.*?)\s*([\d.]+)\s*万?$", p)
        if m:
            name = m.group(1).strip()
            chan[name] += float(m.group(2))
            chan_cust[name].add(code)
        else:
            unparsed.append((code, p))

lines = []
lines.append("CHANNEL totals:")
for k, v in chan.most_common():
    lines.append(f"  {k}: {v:.2f}万  customers={len(chan_cust[k])}")
lines.append(f"UNPARSED sample: {unparsed[:10]}")

# revenue buckets
buckets = collections.Counter()
for code, r in prof.items():
    v = num(r["历史业绩(万元)"])
    if v >= 50: b = "≥50万"
    elif v >= 20: b = "20-50万"
    elif v >= 10: b = "10-20万"
    elif v >= 5: b = "5-10万"
    elif v > 0: b = "<5万"
    else: b = "0"
    buckets[b] += 1
lines.append("REVENUE BUCKETS: " + str(buckets))

# layer x priority
lp = collections.Counter((prof[c]["经营分层"], ops[c]["行动优先级"]) for c in prof)
lines.append("LAYER x PRIORITY: " + str(sorted(lp.items())))

# freq stats
freqs = sorted(num(r["订单频次"]) for r in prof.values())
lines.append(f"ORDER FREQ: min={freqs[0]} max={freqs[-1]} median={freqs[len(freqs)//2]} total={sum(freqs)}")

# 交易特征 patterns
tk = collections.Counter()
for r in prof.values():
    for k in ["高频", "低频", "单次", "多品类", "单一品类", "红冲", "沉默", "跨品类", "集中"]:
        if k in r["交易特征"]:
            tk[k] += 1
lines.append("TRADE FEATURES: " + str(tk.most_common()))

# trust level
lines.append("可信度: " + str(collections.Counter(r["判断可信度"] for r in prof.values()).most_common()))
lines.append("经营潜力: " + str(collections.Counter(r["经营潜力"] for r in prof.values()).most_common()))
lines.append("风险提示: " + str(collections.Counter(r["风险提示"] for r in prof.values()).most_common())[:1500])
lines.append("客户策略: " + str(collections.Counter(r["客户策略"] for r in strat.values()).most_common()))

# build per-customer json
out = []
for code, p in prof.items():
    s = strat[code]; o = ops[code]; c = card[code]
    out.append({
        "客户编码": code,
        "客户名称": p["客户名称"],
        "经营分层": p["经营分层"],
        "历史业绩(万元)": p["历史业绩(万元)"],
        "订单频次": p["订单频次"],
        "交易月份": p["交易月份"],
        "主要产品": p["主要产品"],
        "产品结构": p["产品结构"],
        "交易特征": p["交易特征"],
        "经营潜力": p["经营潜力"],
        "风险提示": p["风险提示"],
        "证据依据": p["证据依据"],
        "判断可信度": p["判断可信度"],
        "经营目标": s["经营目标"],
        "客户策略": s["客户策略"],
        "产品切入点": s["产品切入点"],
        "需求验证方向": s["需求验证方向"],
        "合作方案": s["合作方案(准备态)"],
        "推荐行动": s["推荐行动"],
        "行动时间建议": s["行动时间建议"],
        "经营风险": s["经营风险"],
        "预期验证结果": s["预期验证结果"],
        "失败后调整": s["失败后调整"],
        "行动优先级": o["行动优先级"],
        "优先暂缓理由": o["优先/暂缓理由"],
        "下一步": o["下一步"],
        "经营分类": c["经营分类"],
        "当前业务情况": c["当前业务情况"],
        "潜在机会": c["潜在机会"],
        "推荐销售策略": c["推荐销售策略"],
        "产品切入方向": c["产品切入方向"],
        "下一步行动": c["下一步行动"],
        "风险及阻断": c["风险及阻断"],
        "责任人": c["责任人"],
    })

with open(os.path.join(OUT, "customers.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

with open(os.path.join(OUT, "analysis2.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("\n".join(lines))
