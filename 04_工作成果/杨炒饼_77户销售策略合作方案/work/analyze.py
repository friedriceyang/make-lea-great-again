# -*- coding: utf-8 -*-
import csv, os, json, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.1_真实客户经营学习与精准销售策略训练战\分析成果"
OUT = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"

def load(name):
    p = os.path.join(BASE, name)
    for enc in ("utf-8-sig", "gbk", "utf-8"):
        try:
            with open(p, encoding=enc, newline="") as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    raise RuntimeError(name)

strat = load("精准销售策略库.csv")
prof = load("客户画像库.csv")
ops = load("客户经营作战清单.csv")
card = load("客户行动卡.csv")

rep = []
rep.append(f"rows: strat={len(strat)} prof={len(prof)} ops={len(ops)} card={len(card)}")
rep.append("STRAT cols: " + " | ".join(strat[0].keys()))
rep.append("PROF cols: " + " | ".join(prof[0].keys()))
rep.append("OPS cols: " + " | ".join(ops[0].keys()))
rep.append("CARD cols: " + " | ".join(card[0].keys()))
rep.append("")
rep.append("== strat sample ==")
for k, v in strat[0].items():
    rep.append(f"  {k}: {v}")
rep.append("")
rep.append("== prof sample ==")
for k, v in prof[0].items():
    rep.append(f"  {k}: {v}")
rep.append("")
rep.append("== ops sample ==")
for k, v in ops[0].items():
    rep.append(f"  {k}: {v}")
rep.append("")

# distributions
def dist(rows, col):
    c = collections.Counter(r.get(col, "") for r in rows)
    return c.most_common()

for col in ("经营分层",):
    rep.append(f"PATTERN strat.{col}: {dist(strat, col)}")
for col in ("行动优先级",):
    rep.append(f"OPS.{col}: {dist(ops, col)}")
for col in ("经营分类", "行动优先级"):
    rep.append(f"CARD.{col}: {dist(card, col)}")

# codes
scodes = [r.get("客户编码", "").strip() for r in strat]
pcodes = [r.get("客户编码", "").strip() for r in prof]
rep.append(f"codes unique: strat={len(set(scodes))} prof={len(set(pcodes))}")
rep.append(f"strat - prof: {sorted(set(scodes)-set(pcodes))}")
rep.append(f"prof - strat: {sorted(set(pcodes)-set(scodes))}")

# total revenue
def num(s):
    try:
        return float(str(s).replace(",", "").strip())
    except Exception:
        return None

vals = [(r.get("客户编码"), r.get("客户名称"), num(r.get("历史业绩(万元)"))) for r in prof]
bad = [v for v in vals if v[2] is None]
tot = sum(v[2] for v in vals if v[2] is not None)
rep.append(f"revenue total={tot:.2f}  unparsed={bad[:5]} count={len(bad)}")
rep.append("top10 revenue:")
for c, n, v in sorted([x for x in vals if x[2] is not None], key=lambda x: -x[2])[:12]:
    rep.append(f"  {c} {n} {v}")

# layer x revenue
layer_rev = collections.defaultdict(float)
layer_cnt = collections.Counter()
for r in prof:
    L = r.get("经营分层", "")
    layer_cnt[L] += 1
    v = num(r.get("历史业绩(万元)"))
    if v: layer_rev[L] += v
rep.append("layer counts: " + str(dict(layer_cnt)))
rep.append("layer revenue: " + str({k: round(v, 2) for k, v in layer_rev.items()}))

# main products
rep.append("main product keyword counts:")
kw = collections.Counter()
for r in prof:
    s = r.get("主要产品", "")
    for k in ["复印纸", "打印纸", "纸", "硒鼓", "墨盒", "耗材", "电脑", "台式", "笔记本", "打印", "一体机", "投影", "空调", "家电", "文具", "办公", "服务器", "网络"]:
        if k in s:
            kw[k] += 1
rep.append(str(kw.most_common()))

with open(os.path.join(OUT, "report.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(rep))
print("\n".join(rep))
