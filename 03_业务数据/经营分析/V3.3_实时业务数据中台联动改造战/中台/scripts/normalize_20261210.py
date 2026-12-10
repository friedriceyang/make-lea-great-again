import json, os, collections, datetime
ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
raw = json.load(open(os.path.join(ROOT, "data", "g3_pull_20261210_raw.json"), encoding="utf-8"))

def norm(state):
    if state == 50: return "完成"
    if state == -10: return "已取消"
    return "进行中"

for r in raw["rows"]:
    r["st"] = norm(r["state"])

dst = os.path.join(ROOT, "data", "g3_pull_20261210.json")
json.dump(raw, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

rows = raw["rows"]
print("total", len(rows), "pulledAt", raw["pulledAt"])
for src in ("JW军网", "JD京东"):
    rs = [r for r in rows if r["s"] == src]
    amt = round(sum(r["a"] for r in rs), 2)
    st = dict(collections.Counter(r["st"] for r in rs))
    print(src, len(rs), amt, st)
print("state text", dict(collections.Counter(r["st"] for r in rows)))
print("grand amt", round(sum(r["a"] for r in rows), 2))
# 空归属 / 空客户核查
empty_owner = [r for r in rows if not r.get("c")]
print("empty code", len(empty_owner))
