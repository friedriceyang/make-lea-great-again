# -*- coding: utf-8 -*-
"""V2.8 基线只读保护：快照历史目录（中枢/P0/V2.1~V2.7）哈希，收口比对未回写。"""
import hashlib, os, json, io, datetime

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
HIST = ["20261127_杨炒勺经营分析中枢建设", "P0_真实经营数据迁入",
        "V2.1_单源真实订单数据接入突破战", "V2.2_真实经营诊断与增长作战战役",
        "V2.3_真实销售执行闭环战", "V2.4_首个真实客户解锁与销售验证战",
        "V2.5_销售基础设施解锁与业务权限建设战", "V2.6_最小权限解锁与真实业务验证战",
        "V2.7_单通道业务能力验证与权限落地战"]
SNAP = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.8_现实业务权限落地与责任人协同战\09_证据索引\baseline_hash_snapshot.json"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

snap = {"captured_at": datetime.datetime.now().isoformat(timespec="seconds"), "files": {}}
for d in HIST:
    root = os.path.join(BASE, d)
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.lower().endswith((".csv", ".json", ".md", ".py")):
                fp = os.path.join(dp, fn)
                snap["files"][os.path.relpath(fp, BASE)] = sha(fp)

os.makedirs(os.path.dirname(SNAP), exist_ok=True)
with io.open(SNAP, "w", encoding="utf-8") as f:
    json.dump(snap, f, ensure_ascii=False, indent=1)
print("baseline files:", len(snap["files"]))
