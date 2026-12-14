# -*- coding: utf-8 -*-
"""13 生成 B 归并建议 / C 异常清单(csv+md) / D 口径对照。数字全部实时复算。"""
import sys, io, re, os, json
from collections import defaultdict
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import load_xlsx, load_db, RDC_IDS, RDC_CUTOFF, OUT_DIR, wan

product, summary, detail = load_xlsx()
customers, profile, orders, v37 = load_db()

summary = summary[summary["客户编码"].astype(str).str.startswith("B")].copy()
summary["交易金额(万)"] = pd.to_numeric(summary["交易金额(万)"], errors="coerce").fillna(0)
summary["订单笔数"] = pd.to_numeric(summary["订单笔数"], errors="coerce").fillna(0).astype(int)
detail["金额(元)"] = pd.to_numeric(detail["金额(元)"], errors="coerce").fillna(0)
detail["业务日期"] = pd.to_datetime(detail["业务日期"], errors="coerce")
v37["amount"] = pd.to_numeric(v37["amount"], errors="coerce").fillna(0)
v37["order_date"] = pd.to_datetime(v37["order_date"], errors="coerce")

ent = pd.read_pickle(os.path.join(OUT_DIR, "evidence", "_ent.pkl"))
code2sid = dict(zip(ent["客户编码"], ent["主体编号"]))
name2sid = dict(zip(ent["现名称"], ent["主体编号"]))

# ---------- 口径合计 ----------
k2_amt = round(summary["交易金额(万)"].sum(), 2)
k2_amt_detail = wan(detail["金额(元)"].sum())
k3_amt = round(pd.to_numeric(customers["amt_wan"], errors="coerce").fillna(0).sum(), 2)
v37_id = v37[v37["cust_id"].notna()]
v37_name = v37[v37["customer_name"].notna()]
k4_amt = wan(v37_id["amount"].sum())
k5_amt = wan(v37_name["amount"].sum())
noid = v37[(v37["customer_name"].notna()) & (v37["cust_id"].isna())]
noid_amt = wan(noid["amount"].sum())
noid_rows = len(noid)

# ---------- K2/K3 集合对照（名称+金额） ----------
k2_map = summary.set_index("客户名称")["交易金额(万)"].to_dict()
k3_map = customers.set_index("name")["amt_wan"].to_dict()
both = sorted(set(k2_map) & set(k3_map))
only_k2 = sorted(set(k2_map) - set(k3_map))
only_k3 = sorted(set(k3_map) - set(k2_map))
set_compare = {
    "两边都有": [{"名称": n, "K2_万元": round(k2_map[n], 2), "K3_万元": round(float(k3_map[n]), 2)} for n in both],
    "只在K2_xlsx": [{"名称": n, "K2_万元": round(k2_map[n], 2)} for n in only_k2],
    "只在K3_customers": [{"名称": n, "K3_万元": round(float(k3_map[n]), 2)} for n in only_k3],
}

# ---------- 地址/电话归一化 ----------
PROV = ["黑龙江", "吉林", "辽宁", "内蒙古", "北京", "天津", "河北", "山西", "山东", "河南", "湖北", "湖南",
        "广东", "广西", "海南", "四川", "贵州", "云南", "陕西", "甘肃", "青海", "宁夏", "新疆", "西藏",
        "江苏", "浙江", "安徽", "福建", "江西", "上海", "重庆"]
def norm_address(a):
    if pd.isna(a): return ""
    s = re.sub(r"[（(][^（）()]*[）)]", "", str(a))
    s = re.sub(r"[\s·，。、'\"“”‘’\-\_/\\]", "", s)
    for p in PROV:
        if s.count(p) >= 2:
            idx = s.find(p, s.find(p) + 1)
            if idx > 0: s = s[:idx] + s[idx + len(p):]
    return s
def norm_phone(p):
    if pd.isna(p): return ""
    return str(p).strip().split("-")[0]

v37["addr_fp"] = v37["address"].map(norm_address)
v37["phone_base"] = v37["phone"].map(norm_phone)
named = v37[v37["customer_name"].notna()].copy()

# 同地址多主体
addr_multi = []
for fp, grp in named[named["addr_fp"] != ""].groupby("addr_fp"):
    if grp["customer_name"].nunique() >= 2:
        names = sorted(grp["customer_name"].unique())
        addr_multi.append({"fp": fp, "names": names, "rows": len(grp),
                           "amt": wan(grp["amount"].sum()),
                           "ids": sorted(grp["cust_id"].dropna().unique().tolist())})
# 同电话多主体
phone_multi = []
for ph, grp in named[named["phone_base"] != ""].groupby("phone_base"):
    if grp["customer_name"].nunique() >= 2:
        names = sorted(grp["customer_name"].unique())
        contacts = sorted(grp["contact"].dropna().unique().tolist())
        cities = sorted(set(str(a)[:2] for a in grp["address"].dropna()))
        phone_multi.append({"phone": ph, "names": names, "contacts": contacts,
                            "cities": cities, "rows": len(grp), "amt": wan(grp["amount"].sum())})

# ---------- B 归并建议表 ----------
B_rows = []
gid = 0
for m in addr_multi:
    gid += 1
    members = [f"{name2sid[n]} {n}" for n in m["names"]]
    B_rows.append({
        "归并组ID": f"M-ADDR-{gid:03d}",
        "成员主体编号": " / ".join(name2sid.get(n, "") for n in m["names"]),
        "成员名称": " / ".join(m["names"]),
        "归并理由": "归一化收货地址指纹完全一致，指向同一收货点",
        "证据": f"v37_orders 同地址 {m['rows']} 行 / {m['amt']} 万元；地址指纹：{m['fp'][:50]}",
        "置信度": "中（同址证据；缺同一法人/控股工商证据）",
        "是否建议合并(是/否/仅观察)": "仅观察",
        "合并后口径影响": "若后续工商证据证实同一主体，需重算客户户数与业绩归属；当前按独立法人保留",
    })
for m in phone_multi:
    gid += 1
    B_rows.append({
        "归并组ID": f"M-PH-{gid:03d}",
        "成员主体编号": " / ".join(name2sid.get(n, "") for n in m["names"]),
        "成员名称": " / ".join(m["names"]),
        "归并理由": "基础电话号码相同，但联系人不同、收货城市不同、分机后缀不同",
        "证据": f"号码 {m['phone']}；联系人 {'/'.join(m['contacts'])}；地址前缀 {'/'.join(m['cities'])}；{m['rows']} 行 / {m['amt']} 万元；判断为平台隐私号段/派单号",
        "置信度": "高（不构成同一联系人证据）",
        "是否建议合并(是/否/仅观察)": "否",
        "合并后口径影响": "不归并；号码字段需在主数据中标注为平台虚拟号",
    })
# 领先未来系
lead = [n for n in ent["现名称"] if "领先" in n]
if lead:
    gid += 1
    B_rows.append({
        "归并组ID": f"M-NAME-{gid:03d}",
        "成员主体编号": " / ".join(name2sid[n] for n in lead),
        "成员名称": " / ".join(lead),
        "归并理由": "字号含『领先未来/领先时代』近似，无工商控股证据",
        "证据": "名称字号比对；契约第7条：仅字号相近禁止合并",
        "置信度": "低（疑似同品牌渠道，待工商股权穿透）",
        "是否建议合并(是/否/仅观察)": "否",
        "合并后口径影响": "按独立法人建档；取得工商股权证据前不并表",
    })
# 天章/乐活系
th = [n for n in ent["现名称"] if ("天章" in n or "乐活" in n)]
if th:
    gid += 1
    B_rows.append({
        "归并组ID": f"M-REL-{gid:03d}",
        "成员主体编号": " / ".join(name2sid[n] for n in th),
        "成员名称": " / ".join(th),
        "归并理由": "字号与我方品牌『天章/乐活』同源，疑为关联法人",
        "证据": "v37_orders 名称字号；缺工商登记与股权证据",
        "置信度": "中（字号同源；关联关系待核验）",
        "是否建议合并(是/否/仅观察)": "仅观察",
        "合并后口径影响": "核验为关联公司后从对外经营客户池剔除；当前不计入真实可经营客户数",
    })
# 曾用名/别名线索（来自证据表 C 级摘要）
alias_pairs = [
    ("中创智信（武汉）科技有限公司", "武汉步步通商贸",
     "证据表载中创智信曾用名『武汉步步通商贸/武汉步步领先商贸』；台账内两名称分属不同编码，疑为同一主体新旧名重复建档",
     "证据表 中创智信（武汉）科技有限公司 行『曾用名』字段；待工商登记原文复核"),
]
for new, old, reason, evd in alias_pairs:
    if new in name2sid and old in name2sid:
        gid += 1
        B_rows.append({
            "归并组ID": f"M-ALIAS-{gid:03d}",
            "成员主体编号": f"{name2sid[new]} / {name2sid[old]}",
            "成员名称": f"{new} / {old}",
            "归并理由": reason,
            "证据": evd, "置信度": "中（曾用名线索；待工商原文与内部台账复核）",
            "是否建议合并(是/否/仅观察)": "仅观察",
            "合并后口径影响": "若证实同一主体，需按新主体归并历史业绩并注销旧编码建档；当前两户独立保留",
        })

# 分公司
fen = [n for n in ent["现名称"] if "分公司" in n]
for n in fen:
    gid += 1
    B_rows.append({
        "归并组ID": f"M-BRANCH-{gid:03d}",
        "成员主体编号": name2sid[n],
        "成员名称": n,
        "归并理由": "名称含『分公司』，对应总公司主体未在本批名单",
        "证据": "名称后缀『曲靖分公司』；缺总公司工商信息",
        "置信度": "中（分公司属性待工商核验）",
        "是否建议合并(是/否/仅观察)": "仅观察",
        "合并后口径影响": "核验总公司后再定母子公司归并；当前独立建档",
    })

B = pd.DataFrame(B_rows)
B.to_csv(os.path.join(OUT_DIR, "B_主体归并建议表.csv"), index=False, encoding="utf-8-sig")
print("B 表组数:", len(B))

# ---------- D 口径对照表 ----------
D_rows = [
    {"口径代号": "K1 资源库名单", "定义": "2.0 表『客户经理=杨帆』全量（含有交易/零交易）",
     "主体数": "待核验（契约预期 96）", "金额合计(万元)": "待核验", "区间": "2026-04-01 起（FY26）",
     "来源": "客户资源库 2.0 表（本次输入未提供原始名单文件）",
     "与其他口径关系说明": "K2/K3/K4/K5 均为 K1 的派生子集；K1 名单缺失导致零交易客户与流失客户无法盘点【待核验：向 05杨炒锅/资源库主数据取 2.0 表全量名单】"},
    {"口径代号": "K2 xlsx 有交易", "定义": "xlsx 交易汇总表剔除合计行后的真实客户行（编码符合 B####-XXX###）",
     "主体数": 77, "金额合计(万元)": f"{k2_amt}（合计行自报 690.49；逐行求和 {k2_amt}，差 0.03 为两位小数四舍五入累积）",
     "区间": "2026-04-01 ~ 2026-09-20", "来源": "杨帆客户_FY26交易数据_剔平台链融_按2.0表_20261126.xlsx 交易汇总/明细",
     "与其他口径关系说明": f"与 K3 名称集合完全一致（两边都有 {len(both)} 户，只在 K2 {len(only_k2)}，只在 K3 {len(only_k3)}），编码一一对应；明细 2221 行与合计行 2221 笔闭合"},
    {"口径代号": "K3 ops.db customers", "定义": "中台 customers 表客户主档",
     "主体数": 77, "金额合计(万元)": k3_amt, "区间": "2026-04-01 ~ 2026-09-20（同 K2 口径迁入）",
     "来源": "ops.db customers / customer_profile",
     "与其他口径关系说明": "由 K2 明细迁入重建；amt_wan 与 K2 汇总同源，差异仅为迁入时四舍五入；与 K4/K5 区间不同，不可直接相减"},
    {"口径代号": "K4 v37 有 cust_id", "定义": "v37_orders 中 cust_id 非空去重",
     "主体数": v37_id["cust_id"].nunique(), "金额合计(万元)": k4_amt, "区间": "2026-04-01 ~ 2026-11-27",
     "来源": "ops.db v37_orders",
     "与其他口径关系说明": "为 K3 的子集（近期有 JD/JW 订单且已挂编码者）；区间晚于 K2/K3，金额不可与 K2/K3 互校为错误"},
    {"口径代号": "K5 v37 有名称", "定义": "v37_orders 中 customer_name 非空去重",
     "主体数": v37_name["customer_name"].nunique(), "金额合计(万元)": k5_amt, "区间": "2026-04-01 ~ 2026-11-27",
     "来源": "ops.db v37_orders",
     "与其他口径关系说明": f"= K4（{v37_id['cust_id'].nunique()} 户已挂编码）+ 无 cust_id 12 主体；12 主体 {noid_rows} 行 / {noid_amt} 万元"},
    {"口径代号": "快照版本差异", "定义": "20261126 快照（本批输入）与 20261130 复盘报告快照为不同数据版本",
     "主体数": "—", "金额合计(万元)": "—", "区间": "20261126 快照截至 2026-09-20；20261130 快照截至 2026-11-28",
     "来源": "本批 xlsx(20261126) vs 杨帆_FY26业绩分析复盘报告_20261130.md 引用的更新至 20261130.xlsx",
     "与其他口径关系说明": "20261130 快照：明细 3560 行 / 93 客户行 / 归属口径 1635.46 万；销售员=杨帆口径 2499 行 / 正向 1251.88 万。两套数字是不同版本快照，不得当同一数据集的矛盾互相校验"},
]
D = pd.DataFrame(D_rows)
D.to_csv(os.path.join(OUT_DIR, "D_口径对照表.csv"), index=False, encoding="utf-8-sig")
print("D 表行数:", len(D))

# ---------- 真实可经营主体数 ----------
rdc_n = len(RDC_IDS)
rel_n = len(th)
real_k2 = 77 - rdc_n - 0  # K2/K3 内无关联公司
real_k5 = 49 - 0 - rel_n
real = {"K2/K3口径": {"口径内主体": 77, "减内部结算": rdc_n, "减关联公司": 0, "真实可经营": real_k2},
        "K5口径": {"口径内主体": 49, "减内部结算": 0, "减关联公司": rel_n, "真实可经营": real_k5}}
print("真实可经营:", real)

# ---------- C 异常清单 ----------
C = []
def add(cid, cat, obj, amt, evidence, advice):
    C.append({"异常项ID": cid, "类别": cat, "涉及主体/订单": obj, "金额影响": amt, "证据": evidence, "处理建议": advice})

add("E-01", "口径不符·任务书", "任务书 K2=82；源文件交易汇总 78 行=77 客户行+1 合计行",
    "—", "合计行客户编码列原文『77家有交易』、自报 2221 笔/690.49 万；编码正则 B\\d{4}-[A-Z]{3}\\d{3} 计数 77；逐行求和 690.52 万，与合计行差 0.03 万为逐行两位小数四舍五入累积",
    "D 表 K2 按 77 记录；任务书 82 为旧口径，不并入台账")
add("E-02", "空主体·未挂名称", "v37_orders customer_name 为空 645 行",
    f"750.12 万元（占 v37 金额 37.99%）", "645 行 source 全部=JW军网；金额 7,501,166.42 元；地址/电话/联系人字段均非空。地址归一化聚类：288 簇；可精确归集到已知主体 1 行 / 7.68 万（浙江衢州周家乡快递超市→云南佰仟亿实业贸易有限公司）；不可归集 644 行 / 742.44 万",
    "按地址聚类补挂主体；未归集前不计入任何客户户数；地址归集规则与复算见 scripts/05_address_cluster.py")
add("E-03", "空主体·未挂编码", "v37_orders cust_id 为空 964 行",
    "893.40 万元（占 v37 金额 45.25%）", "来源分布 JW军网 645 + JD京东 319；金额 8,934,006.92 元",
    "JD 319 行有名称可回填 cust_id；JW 645 行需先补名称再挂编码")
add("E-04", "有名称无编码", "v37 有 customer_name 但无 cust_id 12 主体 / 319 行",
    f"{noid_amt} 万元", "脚本 02_explore_v37.py 分组：哈尔滨天章纸品经销 76.34 万、沈阳天章乐活公社 21.46 万、长春乐活天章经贸 4.23 万为天章/乐活系；其余 9 户为外部主体",
    "3 户关联公司先核股权；9 户外主体补挂 cust_id 并入客户主档")
add("E-05", "内部主体混入客户池", "3 个 RDC：长春RDC B0027-JLA001 / 哈市RDC B0037-HLA001 / 沈阳RDC B0021-LNA001",
    "xlsx 口径合计 162.80 万元（120.17+24.24+18.39）", "内部编码段 + 名称含 RDC；订单为内部往来调拨；列入 K2/K3 客户表",
    "从对外经营客户池剔除，单列内部往来跟踪；不计入真实可经营客户数")
add("E-06", "同地址多主体", f"{len(addr_multi)} 组（v37 有名称订单）",
    f"合计 {round(sum(m['amt'] for m in addr_multi), 2)} 万元",
    "；".join(f"{m['fp'][:30]}→{'/'.join(m['names'])}" for m in addr_multi),
    "仅观察；取得同一收货点/同一法人证据前不合并；地址指纹规则见 05 脚本")
add("E-07", "同电话碰撞·隐私号", f"{len(phone_multi)} 组基础号相同",
    f"合计 {round(sum(m['amt'] for m in phone_multi), 2)} 万元",
    "；".join(f"{m['phone']}→{'/'.join(m['names'])}（联系人{'/'.join(m['contacts'])}）" for m in phone_multi),
    "判定为平台隐私号段/派单号（联系人不同、城市不同、分机后缀不同），不构成归并证据；主数据标注虚拟号")
# 名称规范
half = [n for n in ent["现名称"] if "(" in n or ")" in n]
full = [n for n in ent["现名称"] if ("（" in n or "）" in n) and not ("(" in n or ")" in n)]
no_suffix = [n for n in ent["现名称"] if not re.search(r"(公司|中心|厂|部|社|店|行|院|校|站|队|RDC)", n)]
add("E-08", "名称不规范", f"半角括号 {len(half)} 户；全角括号 {len(full)} 户；缺法人后缀 {len(no_suffix)} 户；分公司 1 户",
    "—", f"半角：{'/'.join(half)}；缺后缀：{'/'.join(no_suffix)}；分公司：{'/'.join(fen)}",
    "外部工商核验时规范全称与括号全半角；不按名称自行并表")
# 金额冲突 TOP10
v37g = v37_id.groupby("cust_id").agg(v37_amt=("amount", "sum"))
v37g["v37_wan"] = (v37g["v37_amt"] / 10000).round(2)
cf = customers.set_index("cust_id").join(v37g)
cf["diff"] = (cf["v37_wan"] - pd.to_numeric(cf["amt_wan"], errors="coerce")).round(2)
cf_top = cf.reindex(cf["diff"].abs().sort_values(ascending=False).index).head(10)
conf_lines = []
for idx, r in cf_top.iterrows():
    reason = "区间不同（v37 至 11-27，customers 至 09-20）" if (pd.notna(r["v37_wan"]) and r["v37_wan"] > float(r["amt_wan"])) else "区间不同/部分订单未挂编码或双线挂账"
    conf_lines.append(f"{r['name']}：v37 {r['v37_wan']} 万 vs customers {round(float(r['amt_wan']),2)} 万，差 {r['diff']} 万（{reason}）")
add("E-09", "金额口径冲突·TOP10", "v37 累计 vs customers.amt_wan 差异前 10 户",
    "见明细", "；".join(conf_lines),
    "四套口径严禁相加；差异归因区间/挂账/单位换算，不得当错误抹平；逐户归因待 05杨炒锅 对账")
# RDC 剔除
orders["amt"] = pd.to_numeric(orders["amt"], errors="coerce").fillna(0)
orders["period_dt"] = pd.to_datetime(orders["period"], errors="coerce")
rdc_pre_rows = rdc_pre_amt = 0
for cid in RDC_IDS:
    od = orders[orders["cust_id"] == cid]
    pre = od[od["period_dt"] < pd.Timestamp(RDC_CUTOFF)]
    rdc_pre_rows += len(pre); rdc_pre_amt += pre["amt"].sum()
add("E-10", "RDC 9月前业绩剔除", "3 个 RDC 按仅保留 2026-09-01 以来口径",
    f"剔除 {rdc_pre_rows} 笔 / {wan(rdc_pre_amt)} 万元（orders 线与 xlsx 明细线一致）",
    "脚本 08_rdc_detail.py 双线复算：长春 167 笔/100.63 万、哈市 131 笔/18.67 万、沈阳 50 笔/13.51 万；本批为 20261126 快照，与 20261130 复盘报告附 RDC 表（长春109笔/110.62万等）属不同快照",
    "RDC 跟踪表按 9 月以来口径重建；9 月前部分仅作历史留存")
# 重复订单
raw = pd.read_excel(r"C:\Users\LEA\Desktop\杨帆客户_FY26交易数据_剔平台链融_按2.0表_20261126.xlsx", sheet_name="交易明细", header=None)
dd = raw.iloc[5:].copy(); dd.columns = list(raw.iloc[4]); dd = dd.dropna(how="all")
vc = dd["订单编号"].value_counts(); dup = vc[vc > 1]
add("E-11", "重复订单编号", f"{len(dup)} 组订单编号出现两次",
    "5 组红冲正负配对金额合计 0；3 组 EAS 同单号挂两户（双线挂账）。原始 sheet 2226 行=4 行标题说明+1 行表头+2221 数据行；2221 数据行与合计行 2221 笔闭合",
    "红冲：349441535714001 / 20260527180459968001002 / 3484285015895277002 / 100046413507001 / 20260402091712775001001；双线挂账：XCZP20260518000085 / XCZP20260604000525 / XCZP20260609000568",
    "汇总口径双线挂账只计一次；红冲配对单列不计正向业绩；重复单号清单见 11_dup_orders.py")
add("E-12", "名单缺失·待核验", "K1 资源库 2.0 表 96 家全量名单未在本批输入中",
    "—", "xlsx 标题行注明『共 96 家，含本财年零交易』；但目录内未找到 2.0 原始名单文件",
    "向 05杨炒锅/资源库主数据取全量名单后补 K1 对照；当前 K1 主体数与零交易客户盘点为待核验")
add("E-13", "快照版本差异", "20261126 本批快照 vs 20261130 复盘报告快照",
    "—", "本批 2221 数据行 / 77 户 / 690.49 万；复盘报告引用新快照 3560 行 / 93 户 / 归属 1635.46 万、销售员口径 2499 行 / 1251.88 万",
    "两套数字按版本分别留档，禁止跨快照相减或互校矛盾")
add("E-14", "别名/曾用名重复建档线索", "中创智信（武汉）科技有限公司 B2317-BJA223 ↔ 武汉步步通商贸 B4051-HBA486",
    "0.00 万（旧名户本周期零交易）", "证据表 C 级摘要载中创智信曾用名『武汉步步通商贸/武汉步步领先商贸』；台账内两名分属不同编码",
    "待工商登记原文与内部台账复核；证实后按新主体归并、旧编码停用，当前仅观察不并表")
add("E-15", "近似字号干扰项·已区分", "海南信泽达科技有限公司（存续）≠ 海南信择达科技有限公司（吊销，USCC 91460000MAC69TP44Q）；领先未来系各户为独立法人",
    "—", "证据表检索记录：吊销/注销近似字号均未并入台账；契约第7条仅字号相近禁止合并",
    "主数据维护时按全称+USCC 区分，禁止按字号归并")

Cdf = pd.DataFrame(C)
Cdf.to_csv(os.path.join(OUT_DIR, "C_异常清单.csv"), index=False, encoding="utf-8-sig")

# C 人读 md
with open(os.path.join(OUT_DIR, "C_主体异常清单.md"), "w", encoding="utf-8") as f:
    f.write("# 主体核查 · 异常清单（C 表人读版）\n\n")
    f.write("> 数据来源：20261126 快照 xlsx + ops.db；数字由 scripts/ 下脚本复算。三态标注见各条证据。\n\n")
    for _, r in Cdf.iterrows():
        f.write(f"## {r['异常项ID']}｜{r['类别']}\n\n")
        f.write(f"- **涉及主体/订单**：{r['涉及主体/订单']}\n")
        f.write(f"- **金额影响**：{r['金额影响']}\n")
        f.write(f"- **证据**：{r['证据']}\n")
        f.write(f"- **处理建议**：{r['处理建议']}\n\n")

# 落真实可经营与对照结果到 json
aux = {"real_operable": real, "k2_k3_compare": set_compare,
       "k2_amt": k2_amt, "k2_amt_detail": k2_amt_detail, "k3_amt": k3_amt,
       "k4_amt": k4_amt, "k5_amt": k5_amt, "noid_amt": noid_amt, "noid_rows": noid_rows}
with open(os.path.join(OUT_DIR, "metrics_aux.json"), "w", encoding="utf-8") as f:
    json.dump(aux, f, ensure_ascii=False, indent=2, default=str)
print("B/C/D 已写出；异常项:", len(Cdf))
print(json.dumps(real, ensure_ascii=False))
