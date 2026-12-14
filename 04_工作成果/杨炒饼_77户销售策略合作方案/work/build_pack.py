# -*- coding: utf-8 -*-
"""构建 77 户数据包：客户块、分页、引用编号。"""
import json, os, re, collections

W = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"
d = json.load(open(os.path.join(W, "customers.json"), encoding="utf-8"))

def num(s):
    return float(str(s).replace(",", "").strip() or 0)

for x in d:
    x["业绩"] = num(x["历史业绩(万元)"])
    x["笔数"] = int(num(x["订单频次"]))
    x["活跃月"] = len([m for m in x["交易月份"].split(",") if m.strip()])
    # 渠道
    ch = [p.strip() for p in re.split(r"[；;]", x["产品结构"]) if p.strip()]
    parts = []
    for p in ch:
        m = re.match(r"^(.*?)\s*([\d.]+)\s*万?$", p)
        if m:
            parts.append((m.group(1).strip(), float(m.group(2))))
    tot = sum(v for _, v in parts) or 1
    parts.sort(key=lambda t: -t[1])
    x["渠道"] = "；".join(f"{n} {v/tot*100:.0f}%" for n, v in parts)
    x["主渠道"] = parts[0][0] if parts else "无"
    x["主份额"] = f"{parts[0][1]/tot*100:.0f}%" if parts else "0%"
    x["渠道短语"] = f"{x['主渠道']}{x['主份额']}"
    feat_map = {"跨品类采购": "跨品类", "品类集中": "单品类", "下单高频": "高频",
                "中频": "中频", "低频": "低频", "单次": "单次", "存在红冲/退款记录": "红冲"}
    feats = []
    for seg in re.split(r"[、]", x["交易特征"]):
        seg = seg.strip()
        if seg in feat_map and feat_map[seg] not in feats:
            feats.append(feat_map[seg])
    x["特征短语"] = "·".join(feats)
    x["红冲"] = ("红冲" in x["交易特征"]) or ("红冲" in x["风险提示"])
    x["零业绩"] = x["业绩"] == 0
    x["低可信"] = x["判断可信度"] == "低"
    x["策略词"] = x["客户策略"].split("：")[0]
    # 风险短语
    r = x["风险提示"]
    tags = []
    if x["红冲"]: tags.append("红冲待核")
    if "活跃月份少" in r: tags.append(f"活跃{x['活跃月']}月")
    if "品类单一" in r: tags.append("品类单一")
    if "无明显数据风险" in r: tags.append("无数据风险")
    if x["零业绩"]: tags = ["零业绩待核"]
    if x["低可信"] and "可信度低" not in tags: tags.append("可信度低")
    x["风险短语"] = "·".join(tags) if tags else "—"
    # 门禁
    gates = []
    if x["零业绩"]: gates.append("零业绩")
    if x["红冲"]: gates.append("红冲")
    if x["低可信"]: gates.append("低可信")
    x["门禁"] = "先内部复核" if gates else "可对外接触"
    x["门禁项"] = "/".join(gates) if gates else ""

# 分页：每层 5 户/页
by_layer = collections.defaultdict(list)
for x in d:
    by_layer[x["经营分层"]].append(x)
for L in by_layer:
    by_layer[L].sort(key=lambda x: (-x["业绩"], x["客户编码"]))

import math
pages = []
for L in ["A", "B", "C", "D"]:
    lst = by_layer[L]
    n = len(lst)
    k = math.ceil(n / 5)
    sizes = [n // k + (1 if i < n % k else 0) for i in range(k)]
    pos = 0
    for i, s in enumerate(sizes):
        pages.append({"层": L, "序号": i + 1, "客户": lst[pos:pos + s]})
        pos += s

# 引用编号：每个客户一条，聚合统计若干条
refs = []
rid = 0
code2rid = {}
for x in d:
    rid += 1
    code2rid[x["客户编码"]] = rid
    refs.append({
        "id": rid,
        "fact": f"{x['客户名称']}（{x['客户编码']}）历史业绩{x['业绩']:.2f}万元、{x['笔数']}笔、活跃{x['活跃月']}个月、渠道结构{x['渠道']}、经营分层{x['经营分层']}、行动优先级{x['行动优先级']}、判断可信度{x['判断可信度']}",
        "sources": [
            {"source": "精准销售策略库.csv", "locator": f"行：客户编码={x['客户编码']}", "evidence": f"经营分层={x['经营分层']}；客户策略={x['客户策略']}；产品切入点={x['产品切入点']}；需求验证方向={x['需求验证方向']}"},
            {"source": "客户画像库.csv", "locator": f"行：客户编码={x['客户编码']}", "evidence": f"历史业绩(万元)={x['历史业绩(万元)']}；订单频次={x['订单频次']}；交易月份={x['交易月份']}；产品结构={x['产品结构']}；风险提示={x['风险提示']}"},
            {"source": "客户经营作战清单.csv", "locator": f"行：客户编码={x['客户编码']}", "evidence": f"行动优先级={x['行动优先级']}；下一步={x['下一步']}"},
        ],
        "kind": "direct",
        "status": "源表既有记录（内部经营数据）",
    })

agg = [
    ("客户库共77户，历史业绩合计690.52万元、订单合计2221笔", "SUM(客户画像库.历史业绩)=690.52；SUM(订单频次)=2221；行数=77"),
    ("分层：A层13户、B层18户、C层23户、D层23户", "按 客户画像库.经营分层 计数"),
    ("分层业绩：A层461.89万、B层184.38万、C层36.64万、D层7.61万", "按分层对 历史业绩 求和：461.89+184.38+36.64+7.61=690.52"),
    ("A层占业绩66.9%，A+B两层占93.6%", "461.89/690.52=66.89%；(461.89+184.38)/690.52=93.59%"),
    ("行动优先级：P1共31户（A13+B18），P2共46户（C23+D23）", "客户经营作战清单.行动优先级 与 经营分层 交叉计数：A-P1 13、B-P1 18、C-P2 23、D-P2 23"),
    ("业绩分布：≥50万2户、20-50万8户、10-20万9户、5-10万7户、<5万46户、无业绩5户", "按 历史业绩 分档计数，合计77"),
    ("订单频次中位数7笔，最高499笔", "对 订单频次 排序取中位与最大值"),
    ("渠道结构：G采通601.33万(87.1%)、B采通42.79万(6.2%)、后保物资32.46万(4.7%)、行业物资8.19万(1.2%)", "按 产品结构 分渠道加总；合计684.77万（其余为F+大G采通等3户5.88万）"),
    ("判断可信度：高24户、中43户、低10户", "客户画像库.判断可信度 计数"),
    ("风险与门禁：7户含红冲记录、5户零业绩、10户判断可信度低；其中1户同时零业绩与低可信", "交易特征/风险提示含红冲7户；历史业绩=0的5户；可信度低10户；交集 B4051-HBA486"),
    ("77户中42户提示活跃月份少、品类单一", "客户画像库.风险提示 文本计数"),
]
for fact, deriv in agg:
    rid += 1
    refs.append({
        "id": rid,
        "fact": fact,
        "sources": [{"source": "客户画像库.csv / 客户经营作战清单.csv / 精准销售策略库.csv", "locator": "全表 77 行聚合", "evidence": deriv}],
        "kind": "calculated",
        "status": "基于源表计算的内部经营口径",
        "derivation": deriv,
    })

json.dump({"references": refs, "gaps": [
    "源表未提供客户对外联系方式、预算批文与公告编号，需求性质只能按历史采购判定为弹性/半刚性，不能判定为刚性。",
    "源表未提供竞争对手与历史中标信息，竞争格局一律写「未见公开信息」。",
    "源表未提供SKU、授权到期日与报价，价格与交期不在本稿出现，涉价涉期一律标注「报价需业务核价与授权」。",
]}, open(os.path.join(W, "references.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for i, p in enumerate(pages):
    p["页序"] = i + 1

out = []
for p in pages:
    out.append({
        "层": p["层"], "层内页序": p["序号"], "页序": p["页序"],
        "客户": [{
            "编码": x["客户编码"], "名称": x["客户名称"], "分层": x["经营分层"], "优先级": x["行动优先级"],
            "业绩": f"{x['业绩']:.2f}", "笔数": x["笔数"], "活跃月": x["活跃月"], "渠道": x["渠道"],
            "渠道短语": x["渠道短语"], "特征短语": x["特征短语"],
            "交易特征": x["交易特征"], "策略": x["客户策略"], "切入": x["产品切入点"],
            "验证": x["需求验证方向"], "动作": x["推荐行动"], "时间窗": x["行动时间建议"],
            "风险": x["风险短语"], "门禁": x["门禁"], "门禁项": x["门禁项"], "ref_id": code2rid[x["客户编码"]],
        } for x in p["客户"]],
    })
json.dump(out, open(os.path.join(W, "card_pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("pages:", len(out))
for p in out:
    print(p["页序"], p["层"], p["层内页序"], [c["编码"] for c in p["客户"]])
print("refs:", rid)
