# -*- coding: utf-8 -*-
"""05杨炒锅 · 11月全月双口径复算留证（只读后台明细CSV，不写原始订单）"""
import csv, json, io, sys, os, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = r"D:\makeleagreatagain\03_业务数据\数据台账\20261201_订单后台取数"
DET = os.path.join(BASE, "杨帆_2026年11月订单明细_按服务商排序.csv")
OUTDIR = r"D:\makeleagreatagain\03_业务数据\经营分析\20261201_11月全月口径汇报\底稿"
os.makedirs(OUTDIR, exist_ok=True)

rows = list(csv.DictReader(open(DET, encoding="utf-8-sig")))
for r in rows:
    r["amt"] = float(r["订单金额"])

def agg(rs):
    return {"单量": len(rs), "金额_元": round(sum(x["amt"] for x in rs), 2),
            "金额_万": round(sum(x["amt"] for x in rs) / 1e4, 2)}

all_rows = rows
by_src = collections.defaultdict(list)
for r in rows: by_src[r["来源"]].append(r)
cancel = [r for r in rows if r["状态"] == "已取消"]
done = [r for r in rows if r["状态"] in ("完成", "已完成")]
tail = [r for r in rows if r["下单时间"][:10] in ("2026-11-29", "2026-11-30")]
to28 = [r for r in rows if r["下单时间"][:10] <= "2026-11-28"]

res = {
    "口径说明": "后台实取口径：salespersonId=110，下单时间，JW军网+JD京东，含全部状态；与台账（业务日期/全渠道/正向红冲分列）不可直接相减",
    "全月_全部状态": agg(all_rows),
    "全月_分来源": {k: agg(v) for k, v in by_src.items()},
    "全月_剔已取消": agg([r for r in all_rows if r not in cancel]),
    "全月_已完成": agg(done),
    "已取消": agg(cancel),
    "1-28日_后台下单口径": agg(to28),
    "29-30日_tail补齐": agg(tail),
    "tail_分来源": {k: agg(v) for k, v in collections.defaultdict(list, { }).items()} if False else {
        k: agg(v) for k, v in ((k, [x for x in tail if x["来源"] == k]) for k in ("JW军网", "JD京东"))},
    "tail_状态": dict(collections.Counter(r["状态"] for r in tail)),
}
# tail 明细落 CSV
with open(os.path.join(OUTDIR, "tail_29-30_订单明细.csv"), "w", encoding="utf-8-sig", newline="") as fp:
    w = csv.writer(fp)
    w.writerow(["来源", "项目名称", "对接平台", "订单编号", "订单金额", "服务商账号", "下单时间", "状态", "状态码"])
    for r in sorted(tail, key=lambda x: x["下单时间"]):
        w.writerow([r["来源"], r["项目名称"], r["对接平台"], r["订单编号"], r["订单金额"],
                    r["服务商账号"], r["下单时间"], r["状态"], r["状态码"]])

with open(os.path.join(OUTDIR, "全月口径复核.json"), "w", encoding="utf-8") as fp:
    json.dump(res, fp, ensure_ascii=False, indent=2)

print(json.dumps(res, ensure_ascii=False, indent=1))
print("\ntail 明细已落:", os.path.join(OUTDIR, "tail_29-30_订单明细.csv"))
