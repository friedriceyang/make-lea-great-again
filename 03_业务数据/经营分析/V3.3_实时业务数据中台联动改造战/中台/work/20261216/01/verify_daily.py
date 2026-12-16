# -*- coding: utf-8 -*-
import json, re, os
Z = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
D = Z + r"\data\inquiry_collect_20261216.json"
H = Z + r"\reports\热点_20261216.json"
M = Z + r"\reports\炒面日报_20261216.md"
T = Z + r"\reports\炒面日报_20261216.html"
led = json.load(open(D, encoding="utf-8"))
hot = json.load(open(H, encoding="utf-8"))
cal = led["caliber"]
print("ledger web_collected:", len(led["web_collected"]), "web_expired:", len(led["web_expired"]), "web_leads:", len(led["web_leads"]))
print("caliber:", {k: cal[k] for k in ("total","existing_valid","existing_expired","web_valid","web_expired","web_new_today","leads")})
print("hot items:", len(hot["items"]), "cats:", sorted(set(x["cat"] for x in hot["items"])))
for x in hot["items"]:
    assert all(x.get(k) for k in ("title","cat","source","url","time","summary")), x
    assert x["cat"] in ("m","pp","c","y","o","g")
print("hot fields OK")
md = open(M, encoding="utf-8").read()
html = open(T, encoding="utf-8").read()
print("md len", len(md), "html len", len(html))
# 1) markdown 中列出的标讯编号数
ids_md = re.findall(r"(WEB-20261216-\d+|WEB-202612\d\d-\d+|LEAD-[A-Z0-9-]+)", md)
print("md id tokens:", len(ids_md), "unique:", len(set(ids_md)))
print("md head:\n" + md[:1500])
print("--- md section headers:")
for line in md.splitlines():
    if line.startswith("#"): print("  ", line)
# 2) html structure checks
print("html title:", re.search(r"<title>(.*?)</title>", html).group(1) if re.search(r"<title>(.*?)</title>", html) else None)
for pat in ("**", "|---"):
    print("residue", repr(pat), ":", html.count(pat))
print("tables:", html.count("<table"), "/", html.count("</table>"))
print("open div", html.count("<div"), "close div", html.count("</div>"))
print("md 26 occurrences context:", [m.start() for m in re.finditer("26 条|26条", md)][:5])
# 3) 每条有效标讯是否进 md
missing = [x["inq_id"] for x in led["web_collected"] if x["inq_id"] not in md and x["name"][:8] not in md]
print("valid web missing in md:", missing)
missing_lead = [x["inq_id"] for x in led["web_leads"] if x["inq_id"] not in md and x["name"][:8] not in md]
print("leads missing in md:", missing_lead)
# 4) 过期/关闭条目是否单列
for x in led["web_expired"]:
    print("expired:", x["inq_id"], x["deadline"], "| in md:", x["inq_id"] in md or x["name"][:6] in md)