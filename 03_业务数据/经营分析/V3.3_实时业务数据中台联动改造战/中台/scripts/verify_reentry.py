# -*- coding: utf-8 -*-
import csv, json, sqlite3, collections, os

CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
JSON = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\汇总数据.json"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print("CSV 数据行:", len(rows))

def amt(r):
    try: return float(r["订单金额"] or 0)
    except: return 0.0

total = round(sum(amt(r) for r in rows), 2)
print("CSV 金额合计:", total)

# 按日
by_day = collections.defaultdict(lambda: [0, 0.0])
by_src = collections.defaultdict(lambda: [0, 0.0])
by_status = collections.defaultdict(lambda: [0, 0.0])
for r in rows:
    d = r["下单时间"][:10]
    by_day[d][0]+=1; by_day[d][1]+=amt(r)
    by_src[r["来源"]][0]+=1; by_src[r["来源"]][1]+=amt(r)
    by_status[f'{r["来源"]}·{r["状态"]}'][0]+=1; by_status[f'{r["来源"]}·{r["状态"]}'][1]+=amt(r)

print("\n== 按来源 ==")
for k,v in sorted(by_src.items(), key=lambda x:-x[1][1]):
    print(k, v[0], round(v[1],2))

print("\n== 12月开局(12-01/02) ==")
dec = [r for r in rows if r["下单时间"][:10] >= "2026-12-01"]
print("单量:", len(dec), "金额:", round(sum(amt(r) for r in dec),2))
for r in dec:
    print(" ", r["下单时间"], r["来源"], r["订单编号"], amt(r), r["状态"], r["服务商账号"])

print("\n== 取消单 ==")
for r in rows:
    if "取消" in r["状态"]:
        print(" ", r["下单时间"], r["来源"], r["订单编号"], amt(r), r["服务商账号"])

# 重复组：同来源+同单号+同时间
key = collections.defaultdict(list)
for r in rows:
    key[(r["来源"], r["订单编号"], r["下单时间"])].append(r)
dups = {k:v for k,v in key.items() if len(v)>1}
print("\n== 同来源+单号+时间 重复组:", len(dups), "==")
for k,v in dups.items():
    print(" ", k, [amt(x) for x in v])

# 与 json 比对
j = json.load(open(JSON, encoding="utf-8"))
print("\n== 与汇总json比对 ==")
print("json 合计:", j["合计"]["单量"], j["合计"]["金额"], "| CSV:", len(rows), total)
print("json 11月:", j["11月"]["单量"], j["11月"]["金额"])
print("json 12月:", j["12月1-2日"]["单量"], j["12月1-2日"]["金额"])

# 入库核对：v37_orders 结构与 12 月单号
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
print("\n== v37_orders 列 ==")
cols=[c[1] for c in cur.execute("PRAGMA table_info(v37_orders)")]
print(cols)
# 找单号列
code_col = next((c for c in cols if "code" in c.lower() or "order" in c.lower() or "单号" in c), None)
print("单号列候选:", code_col)
dec_codes = {r["订单编号"] for r in dec}
if code_col:
    db_codes = {x[0] for x in cur.execute(f"SELECT {code_col} FROM v37_orders")}
    hit = dec_codes & db_codes
    print("12月开局单号在 v37_orders 命中:", len(hit), "/", len(dec_codes))
    miss = dec_codes - db_codes
    if miss: print("未命中:", list(miss)[:10])
con.close()
