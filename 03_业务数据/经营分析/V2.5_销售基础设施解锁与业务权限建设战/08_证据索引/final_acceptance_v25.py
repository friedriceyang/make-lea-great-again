# -*- coding: utf-8 -*-
"""V2.5 终验：CSV BOM/表头/行数/编号/枚举/禁虚构扫描；汇总计数供 N/A/P 报告。"""
import csv, io, os, json, collections, re

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.5_销售基础设施解锁与业务权限建设战"

def read(rel):
    p = os.path.join(ROOT, rel)
    raw = open(p, "rb").read()
    bom = raw[:3] == b"\xef\xbb\xbf"
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return bom, rows

FILES = {
 "WP1 entity": r"01_客户主体主数据\customer_entity.csv",
 "WP1 relation": r"01_客户主体主数据\customer_contact_relation.csv",
 "WP1 C清单": r"01_客户主体主数据\C_客户主体核验清单.csv",
 "WP1 归并": r"01_客户主体主数据\归并裁决清单.csv",
 "WP2 补缺台账": r"02_数据补缺\补缺任务台账.csv",
 "WP2 授权清单": r"02_数据补缺\数据源授权清单.csv",
 "WP2 E单位": r"03_单位及品类主数据\E_单位主数据.csv",
 "WP2 F品类": r"03_单位及品类主数据\F_品类主数据.csv",
 "WP3 supply": r"04_供货能力库\supply_capability.csv",
 "WP3 H索引": r"04_供货能力库\H_供应商及供货证据索引.csv",
 "WP4 I矩阵": r"05_业务授权体系\I_销售授权矩阵.csv",
 "WP4 J台账": r"05_业务授权体系\J_审批台账.csv",
 "WP5 K任务": r"06_销售执行工具链\K_销售执行任务台账.csv",
 "WP5 L模板": r"06_销售执行工具链\L_执行回执模板.csv",
}
out = {}
for k, rel in FILES.items():
    bom, rows = read(rel)
    out[k] = {"bom": bom, "rows": len(rows), "header": list(rows[0].keys()) if rows else []}

# status distributions
def dist(rel, col):
    _, rows = read(rel)
    return dict(collections.Counter(r.get(col, "") for r in rows))

out["entity 核验状态"] = dist(FILES["WP1 entity"], "核验状态")
out["relation 核验状态"] = dist(FILES["WP1 relation"], "核验状态")
out["relation 关联状态"] = dist(FILES["WP1 relation"], "关联状态")
out["C清单 结论"] = dist(FILES["WP1 C清单"], "核验结论")
out["归并 结论"] = dist(FILES["WP1 归并"], "裁决结论")
out["补缺 回执状态"] = dist(FILES["WP2 补缺台账"], "回执状态")
out["补缺 完成状态"] = dist(FILES["WP2 补缺台账"], "完成状态")
out["供货 核验状态"] = dist(FILES["WP3 supply"], "核验状态")
out["供货 库存状态"] = dist(FILES["WP3 supply"], "库存状态")
out["供货 授权状态"] = dist(FILES["WP3 supply"], "授权状态")
out["J 审批状态"] = dist(FILES["WP4 J台账"], "审批状态")
out["K 任务状态"] = dist(FILES["WP5 K任务"], "任务状态")
out["K 审批状态"] = dist(FILES["WP5 K任务"], "审批状态")

# forbidden affirmative fantasy scan (negation context ignored; flag affirmative claims)
FORB = ["已成交", "成交意向", "已签约", "毛利为", "可供货（已核验"]
hits = {}
for k, rel in FILES.items():
    _, rows = read(rel)
    h = []
    for r in rows:
        for kk, v in r.items():
            if v and any(w in v for w in ["已成交", "成交意向", "已签约"]):
                h.append((r.get("entity_id") or r.get("contact_id") or r.get("核验编号") or r.get("审批编号") or r.get("任务编号"), kk))
    hits[k] = h
out["forbidden"] = hits

# ID continuity
def cont(rel, col, prefix):
    _, rows = read(rel)
    ids = [r[col] for r in rows if r[col].startswith(prefix)]
    nums = sorted(int(x.rsplit("-",1)[-1]) for x in ids if re.match(r".*-\d+$", x))
    return len(ids), nums == list(range(1, len(nums)+1)) if nums else None

out["cont E清单"] = cont(FILES["WP1 C清单"], "核验编号", "V25-E")
out["cont F供货"] = cont(FILES["WP3 H索引"], "证据编号", "EV-V25")
out["cont APR"] = cont(FILES["WP4 J台账"], "审批编号", "V25-APR")
out["cont TASK"] = cont(FILES["WP5 K任务"], "任务编号", "V25-TASK")

print(json.dumps(out, ensure_ascii=False, indent=1))
