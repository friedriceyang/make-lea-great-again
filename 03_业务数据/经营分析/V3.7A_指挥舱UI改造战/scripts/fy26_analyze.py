# -*- coding: utf-8 -*-
import openpyxl, io, sys, csv, json, collections, datetime, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
P = r"D:\WXWork\1688857833560494\Cache\File\2026-11\杨帆客户_FY26交易数据_剔平台链融_按2.0表_更新至20261130.xlsx"
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
os.makedirs(OUT, exist_ok=True)
RDC = {"哈市RDC", "沈阳RDC", "长春RDC"}
CUTOFF = "2026-09-01"

wb = openpyxl.load_workbook(P, read_only=True, data_only=True)
ws = wb['交易明细']
rows = list(ws.iter_rows(min_row=6, values_only=True))

def f(x):
    try: return float(x)
    except: return 0.0

all_yf = []          # 销售员=杨帆（裁剪前）
kept = []            # 最终口径
dropped_rdc_pre9 = []  # RDC 被剔除的 9 月前订单
for r in rows:
    name, code, dt, oid, l1, l2, src, sp, amt = (list(r)+[None]*9)[:9]
    if name is None and code is None and amt is None: continue
    rec = dict(name=name, code=code, dt=str(dt) if dt else "", oid=str(oid) if oid else "",
               l1=l1, l2=l2, src=src, sp=sp, amt=f(amt))
    if sp != "杨帆": continue
    all_yf.append(rec)
    is_rdc = str(name) in RDC
    if is_rdc and str(dt) < CUTOFF:
        dropped_rdc_pre9.append(rec)
        continue
    kept.append(rec)

def agg(recs):
    pos = [x for x in recs if x["amt"] >= 0]
    neg = [x for x in recs if x["amt"] < 0]
    return {
        "rows": len(recs),
        "pos_rows": len(pos),
        "pos_amt": round(sum(x["amt"] for x in pos), 2),
        "neg_rows": len(neg),
        "neg_amt": round(sum(x["amt"] for x in neg), 2),
        "cust_cnt": len({x["code"] for x in recs if x["code"]}),
        "aov": round(sum(x["amt"] for x in pos)/len(pos), 2) if pos else 0,
    }

print("=== 销售员=杨帆（裁剪前） ===")
print(json.dumps(agg(all_yf), ensure_ascii=False))
print("=== 最终口径（RDC 仅 9 月以来） ===")
print(json.dumps(agg(kept), ensure_ascii=False))
print("RDC 被剔除的 9 月前订单:", len(dropped_rdc_pre9),
      "金额", round(sum(x['amt'] for x in dropped_rdc_pre9),2))

# 月度
def by_month(recs):
    m = collections.defaultdict(lambda: {"rows":0,"amt":0.0})
    for x in recs:
        k = x["dt"][:7]
        m[k]["rows"] += 1
        if x["amt"] >= 0: m[k]["amt"] += x["amt"]
    return [{"period":k,"rows":v["rows"],"amt":round(v["amt"],2)} for k,v in sorted(m.items())]
print("\n月度(最终):", json.dumps(by_month(kept), ensure_ascii=False))

# 品类一级 / 二级 / 渠道
def group(recs, key):
    g = collections.defaultdict(lambda: {"rows":0,"amt":0.0})
    for x in recs:
        g[x[key] or "未知"]["rows"] += 1
        if x["amt"] >= 0: g[x[key] or "未知"]["amt"] += x["amt"]
    return [{"name":k,"rows":v["rows"],"amt":round(v["amt"],2)} for k,v in sorted(g.items(), key=lambda kv:-kv[1]["amt"])]
print("\n品类一级:", json.dumps(group(kept,"l1"), ensure_ascii=False))
print("\n品类二级:", json.dumps(group(kept,"l2"), ensure_ascii=False))
print("\n单据来源:", json.dumps(group(kept,"src"), ensure_ascii=False))

# TOP 客户
cust = collections.defaultdict(lambda: {"rows":0,"amt":0.0,"code":"","name":""})
for x in kept:
    c = cust[x["code"]]; c["rows"] += 1; c["name"]=x["name"]; c["code"]=x["code"]
    if x["amt"] >= 0: c["amt"] += x["amt"]
top = sorted(cust.values(), key=lambda c:-c["amt"])
print("\n客户数(最终):", len(top))
print("TOP15:")
for c in top[:15]:
    print("  ", c["code"], c["name"][:22], round(c["amt"]/10000,2), "万", c["rows"], "笔")

# RDC 专项
print("\n=== RDC 专项（最终口径，9月以来） ===")
for rdc in RDC:
    r = [x for x in kept if x["name"]==rdc]
    print("  ", rdc, json.dumps(agg(r), ensure_ascii=False))
print("\n=== RDC 9月前被剔除明细汇总 ===")
for rdc in RDC:
    r = [x for x in dropped_rdc_pre9 if x["name"]==rdc]
    print("  ", rdc, "剔除笔数", len(r), "金额", round(sum(x['amt'] for x in r),2))

# 负向明细
neg = [x for x in kept if x["amt"]<0]
print("\n负向(红冲/退款)行数:", len(neg), "金额:", round(sum(x['amt'] for x in neg),2))
neg_by = collections.defaultdict(lambda: {"rows":0,"amt":0.0})
for x in neg:
    neg_by[x["name"]]["rows"]+=1; neg_by[x["name"]]["amt"]+=x["amt"]
for n,v in sorted(neg_by.items(), key=lambda kv:kv[1]["amt"]):
    print("  ", n, v["rows"], "笔", round(v["amt"],2))

# 落盘筛选后明细 CSV
with open(os.path.join(OUT,"杨帆_FY26_订单筛选明细.csv"),"w",encoding="utf-8-sig",newline="") as fp:
    w = csv.writer(fp)
    w.writerow(["客户名称","客户编码","业务日期","订单编号","产品一级","产品二级","单据来源","销售员","金额(元)","口径标记"])
    for x in kept:
        mark = "RDC-9月以来" if str(x["name"]) in RDC else "全量"
        w.writerow([x["name"],x["code"],x["dt"],x["oid"],x["l1"],x["l2"],x["src"],x["sp"],x["amt"],mark])

# 汇总 JSON
summary = {
    "scope": "销售员=杨帆；哈市RDC/沈阳RDC/长春RDC 仅保留 2026-09-01 以来；其余客户全量(2026-04-01起)",
    "cutoff": CUTOFF,
    "before_yangfan": agg(all_yf),
    "final": agg(kept),
    "rdc_dropped_pre9": {"rows": len(dropped_rdc_pre9), "amt": round(sum(x['amt'] for x in dropped_rdc_pre9),2)},
    "monthly": by_month(kept),
    "cat_l1": group(kept,"l1"), "cat_l2": group(kept,"l2"), "source": group(kept,"src"),
    "top_customers": [{"code":c["code"],"name":c["name"],"amt_wan":round(c["amt"]/10000,2),"rows":c["rows"]} for c in top],
    "rdc": {rdc: agg([x for x in kept if x["name"]==rdc]) for rdc in RDC},
    "neg_by_cust": {n:{"rows":v["rows"],"amt":round(v["amt"],2)} for n,v in neg_by.items()},
}
with open(os.path.join(OUT,"fy26_summary.json"),"w",encoding="utf-8") as fp:
    json.dump(summary, fp, ensure_ascii=False, indent=1)
wb.close()
print("\n产物目录:", OUT)
