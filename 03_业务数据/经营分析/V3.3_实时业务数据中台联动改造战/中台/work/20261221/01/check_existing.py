# -*- coding: utf-8 -*-
import json, os
M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
doc = json.load(open(os.path.join(M, "data", "inquiry_collect_20261220.json"), encoding="utf-8"))
rows = doc["web_collected"] + doc["web_expired"]
keys = ["重庆工商大学", "重庆市第七人民医院", "宝应县", "重庆两江新区人民医院", "重庆市第五人民医院", "重庆理工大学", "浙江省中医院", "孝感", "涿鹿", "中国人民银行吉林市分行", "望京", "成都气象", "广州海关"]
for k in keys:
    hits = [x for x in rows if k in (x.get("name","") + x.get("buyer",""))]
    print("==", k, len(hits))
    for h in hits:
        print(" ", h.get("inq_id"), h.get("deadline"), h.get("status"), h.get("buyer"), h.get("name")[:60])
print("valid fields sample:")
print(json.dumps(doc["web_collected"][0], ensure_ascii=False, indent=1))
print("expired fields sample:")
print(json.dumps(doc["web_expired"][0], ensure_ascii=False, indent=1))
print("top keys", doc.keys())
print("meta", json.dumps(doc["meta"], ensure_ascii=False, indent=1))
print("leads sample", json.dumps(doc["leads"][0], ensure_ascii=False, indent=1))
print("existing_valid", json.dumps(doc["existing_valid"], ensure_ascii=False, indent=1)[:1500])