# -*- coding: utf-8 -*-
import os, json, io
BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
for rel in ("data\\snapshot.json", "nightcity\\data\\snapshot.json"):
    p = os.path.join(BASE, rel)
    d = json.load(io.open(p, encoding="utf-8"))
    print("===", rel, "size", os.stat(p).st_size)
    print("  meta:", json.dumps(d.get("meta", {}), ensure_ascii=False))
    print("  tasks_today:", d.get("tasks_today"), "tasks:", len(d.get("tasks", [])),
          "feed:", len(d.get("feed", [])))
    v = d.get("v37_inquiry") or []
    print("  v37_inquiry rows:", len(v))
    cq = [x.get("inq_id") for x in v if x.get("buyer") == "重庆理工大学"]
    print("  重庆理工:", cq)
