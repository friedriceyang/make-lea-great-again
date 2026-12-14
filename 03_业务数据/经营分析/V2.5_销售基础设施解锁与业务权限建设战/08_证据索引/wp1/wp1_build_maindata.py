# -*- coding: utf-8 -*-
"""
V2.5 WP1 客户主体主数据建设（02杨炒粉·客户研究员；05杨炒锅 台账协；06杨炒勺 复核协）
只读底座：V2.1 dim_customer/fact_order/fact_order_line；V2.2 C表/D池；V2.3 A名单/E清单；V2.4 A评估/B回执。
只写 V2.5 目录：01_客户主体主数据/ 下 4 张 CSV。
标准库：csv/io/os/collections/re/datetime/json；禁 pandas。
"""
import csv, io, os, re, json, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "02_迁入数据表")
V21IDX = os.path.join(BASE, "V2.1_单源真实订单数据接入突破战", "04_证据索引")
V22 = os.path.join(BASE, "V2.2_真实经营诊断与增长作战战役")
V23 = os.path.join(BASE, "V2.3_真实销售执行闭环战")
V24 = os.path.join(BASE, "V2.4_首个真实客户解锁与销售验证战")
V25 = os.path.join(BASE, "V2.5_销售基础设施解锁与业务权限建设战")
OUT = os.path.join(V25, "01_客户主体主数据")
os.makedirs(OUT, exist_ok=True)

BASE_DATE = "2026-11-28"

def read_csv(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def is_mask(v):
    return ("*" in v) or ("掩码" in v) or ("占位" in v)

def is_title(name):
    return bool(re.search(r"(先生|女士|小姐|总|经理|老师|师傅)$", name))

def phone_kind(v):
    if is_mask(v):
        return "掩码号码，明文不可得"
    if re.fullmatch(r"1\d{10}", v):
        return "11 位手机号，格式合规"
    if not v.strip():
        return "联系方式留空"
    return "座机/分机或复合号码，格式待核"

# ---------- 读取底座 ----------
dim = read_csv(os.path.join(V21, "dim_customer.csv"))
order = read_csv(os.path.join(V21, "fact_order.csv"))
line = read_csv(os.path.join(V21, "fact_order_line.csv"))
c_tab = {r["cust_id"]: r for r in read_csv(os.path.join(V22, "02_客户经营分析", "C_客户分层候选表.csv"))}
d_pool = {r["cust_id"]: r for r in read_csv(os.path.join(V22, "03_客户增长机会", "D_客户增长机会池.csv"))}
v23_a = {r["cust_id"]: r for r in read_csv(os.path.join(V23, "01_客户试点", "A_首轮试点客户名单及去重结果.csv"))}
v24_a = {r["cust_id"]: r for r in read_csv(os.path.join(V24, "01_客户筛选", "A_首选客户评估报告.csv"))}
v21_merge = read_csv(os.path.join(V21IDX, "客户归并待核验清单_V21.csv"))

line_orders = {r["order_id"] for r in line}

# ---------- 订单复算（有效口径：deliver_status ≠ 已取消） ----------
agg = collections.defaultdict(lambda: {
    "channels": set(), "valid_n": 0, "valid_amt": 0.0, "cancel_n": 0,
    "status": collections.Counter(), "line_p": 0, "line_a": 0, "last": "", "valid_channels": set(),
})
for o in order:
    a = agg[o["cust_id"]]
    a["channels"].add(o["platform_channel"])
    a["status"][o["deliver_status"]] += 1
    if o["deliver_status"] == "已取消":
        a["cancel_n"] += 1
    else:
        a["valid_n"] += 1
        try:
            a["valid_amt"] += float(o["order_amt"] or 0)
        except ValueError:
            pass
        a["valid_channels"].add(o["platform_channel"])
        if o["order_date"] > a["last"]:
            a["last"] = o["order_date"]
        if o["order_id"] in line_orders:
            a["line_p"] += 1
        else:
            a["line_a"] += 1

# ---------- 重名 / 同号 / 掩码分组 ----------
name_groups = collections.defaultdict(list)
for r in dim:
    name_groups[r["cust_name"]].append(r["cust_id"])
dup_names = {k: v for k, v in name_groups.items() if len(v) > 1}

phone_groups = collections.defaultdict(list)
for r in dim:
    v = r["cust_short_name"]
    if re.fullmatch(r"1\d{10}", v):
        phone_groups[v].append(r["cust_id"])
dup_phones = {k: v for k, v in phone_groups.items() if len(v) > 1}

mask_ids = [r["cust_id"] for r in dim if is_mask(r["cust_short_name"])]
mask_set = set(mask_ids)

# 无明细：全部有效单均无明细
all_no_line = []
for cid, a in agg.items():
    if a["valid_n"] > 0 and a["line_p"] == 0:
        all_no_line.append(cid)
all_no_line_set = set(all_no_line)

ORG_RE = re.compile(r"(公司|部队|集团|中心|食堂|营房|厂|店|供应站|平台|办公室)")
REMARK_RE = re.compile(r"(\[\d+\]|（[^）]*）|\(\d+\)|[0-9]{3,})")

def risk_tags(r, a):
    tags = []
    cid = r["cust_id"]; name = r["cust_name"]; short = r["cust_short_name"]
    if len(dup_names.get(name, [])) > 1:
        tags.append("重名")
    if is_title(name):
        tags.append("称谓暂定名")
    if is_mask(short):
        tags.append("掩码电话")
    if "*" in name:
        tags.append("名称掩码")
    if REMARK_RE.search(name):
        tags.append("名称夹带备注")
    if ORG_RE.search(name):
        tags.append("疑似机构/部队名")
    if cid in all_no_line_set:
        tags.append("无明细")
    if cid in {x for v in dup_phones.values() for x in v}:
        tags.append("同号线索")
    if re.match(r"^省", r["city"] or ""):
        tags.append("城市前缀残留")
    return tags

# ---------- 10 户入选名单（V2.3 A 名单「入选」） ----------
ten = [cid for cid, r in v23_a.items() if r["入选/剔除"].strip() == "入选"]
ten = sorted(ten, key=lambda x: v23_a[x].get("候选分层", ""))
# 固定按 V2.4 A 报告顺序优先，保证 CUST-V2-0001 为首
ten_order = ["CUST-V2-0001", "CUST-V2-0002", "CUST-V2-0057", "CUST-V2-0177", "CUST-V2-0052",
             "CUST-V2-0042", "CUST-V2-0110", "CUST-V2-0027", "CUST-V2-0126", "CUST-V2-0092"]
ten = [x for x in ten_order if x in set(ten)]
assert len(ten) == 10, f"入选 10 户核对失败: {len(ten)}"

# =====================================================================
# 1) customer_entity.csv
# =====================================================================
ENTITY_HEADER = ["entity_id", "主体名称", "主体性质", "主体标识类型", "主体标识号", "主体来源",
                 "核验状态", "核验依据", "核验时间", "核验人员", "关联联系人", "关联渠道",
                 "关联历史订单数", "关联历史订单金额", "风险状态", "备注"]

entity_rows = []
for r in dim:
    cid = r["cust_id"]; a = agg[cid]
    c = c_tab.get(cid, {}); d = d_pool.get(cid, {})
    tags = risk_tags(r, a)
    channels = "、".join(sorted(a["channels"]))
    notes = []
    if c.get("候选分层"):
        notes.append(f"V2.2候选分层:{c['候选分层']}")
    if c.get("数据可信度"):
        notes.append(f"可信度:{c['数据可信度']}")
    if d.get("opp_id"):
        notes.append(f"商机:{d['opp_id']}({d.get('机会类型','')})")
    if v24_a.get(cid, {}).get("档位"):
        notes.append(f"V2.4档位:{v24_a[cid]['档位']}")
    if r["parent_cust_id"].strip():
        notes.append("存在父键待核")
    else:
        notes.append("parent_cust_id 空/merge_flag=N")
    entity_rows.append({
        "entity_id": f"ENT-PROV-{cid}",
        "主体名称": r["cust_name"],
        "主体性质": "待核验",
        "主体标识类型": "",
        "主体标识号": "",
        "主体来源": r["data_source"],
        "核验状态": "待核验",
        "核验依据": "dim_customer 联系人档案建档；主体全称/性质/证件号/联系人关系均无授权证据，evidence_level=待核实",
        "核验时间": "",
        "核验人员": "",
        "关联联系人": cid,
        "关联渠道": channels,
        "关联历史订单数": str(a["valid_n"]),
        "关联历史订单金额": f"{a['valid_amt']:.2f}",
        "风险状态": "；".join(tags) if tags else "无标注",
        "备注": "；".join(notes),
    })

with io.open(os.path.join(OUT, "customer_entity.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=ENTITY_HEADER)
    w.writeheader()
    w.writerows(entity_rows)

# =====================================================================
# 2) customer_contact_relation.csv
# =====================================================================
REL_HEADER = ["contact_id", "entity_id", "关联依据", "关联状态", "来源渠道", "核验状态", "核验时间", "备注"]
rel_rows = []
for r in dim:
    cid = r["cust_id"]
    rel_rows.append({
        "contact_id": cid,
        "entity_id": f"ENT-PROV-{cid}",
        "关联依据": "联系人档案，主体关系未登记",
        "关联状态": "待关联",
        "来源渠道": "G采通",
        "核验状态": "待核验",
        "核验时间": "",
        "备注": "联系人≠交易主体；归并裁决结案前不并码、不合并复购与金额",
    })

with io.open(os.path.join(OUT, "customer_contact_relation.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=REL_HEADER)
    w.writeheader()
    w.writerows(rel_rows)

# =====================================================================
# 3) C_客户主体核验清单.csv
# =====================================================================
C_HEADER = ["核验编号", "contact_id", "暂定名称", "渠道", "核验项", "现状证据", "核验结论",
            "阻断或疑点", "补证要求", "责任岗位", "证据索引"]

EV_BASE = ("dim_customer.csv（cust_id/cust_name/cust_short_name/cust_type/province/city/"
           "parent_cust_id/merge_flag/data_source/evidence_level）；fact_order.csv；fact_order_line.csv；"
           "C_客户分层候选表.csv；D_客户增长机会池.csv；V2.3 E_客户主体核验清单.csv；V2.4 B_主体核验回执.csv")

def status_split_str(a):
    return "、".join(f"{k}{v}笔" for k, v in sorted(a["status"].items()))

c_rows = []
seq = 0

def add_c(cid, name, channel, item, evidence, block, fix, owner, evidence_idx=EV_BASE, conclusion="待核验"):
    global seq
    seq += 1
    c_rows.append({
        "核验编号": f"V25-E-{seq:03d}",
        "contact_id": cid,
        "暂定名称": name,
        "渠道": channel,
        "核验项": item,
        "现状证据": evidence,
        "核验结论": conclusion,
        "阻断或疑点": block,
        "补证要求": fix,
        "责任岗位": owner,
        "证据索引": evidence_idx,
    })

OWNER_02 = "02杨炒粉·客户研究员"
OWNER_05 = "05杨炒锅·数据台账专员"
OWNER_02_00 = "02杨炒粉·客户研究员；00杨炒饭·销售作战指挥官（审批）"

for cid in ten:
    r = next(x for x in dim if x["cust_id"] == cid)
    a = agg[cid]; c = c_tab.get(cid, {}); d = d_pool.get(cid, {})
    name = r["cust_name"]; short = r["cust_short_name"]
    channel = "、".join(sorted(a["channels"]))
    dup_n = len(dup_names.get(name, []))
    kind = "姓氏+先生/女士联系人泛称" if is_title(name) else "暂定姓名（全名样式，主体全称未核）"
    city_note = f"城市=「{r['city']}」" + ("，残留「省」前缀待地址字典复核" if re.match(r"^省", r["city"] or "") else "")
    opp = d.get("opp_id", "无表内商机号")

    # 1 主体名称
    add_c(cid, name, channel, "主体名称",
        f"dim_customer.cust_name=「{name}」（{kind}）；表内无单位/机构全称字段取值；cust_short_name 存联系方式，不构成主体名称；C 表标注「联系人层级暂定名，非主体全称」。",
        "交易主体全称缺失，联系人称谓/暂定名不可视为主体名称；核验完成前不得按单位客户建档、不得以该名称作为签约主体。",
        "补录交易主体全称（单位全称或法定个人姓名），与证件/合同抬头一致；02杨炒粉建档、05杨炒锅台账复核。",
        OWNER_02)
    # 2 主体性质
    add_c(cid, name, channel, "主体性质",
        "dim_customer.cust_type=「其他」；底座无证件号/统一社会信用代码字段及取值；无个人/单位/机关/经办人属性登记；fact_order 各单亦无主体性质字段。",
        "无法判定交易主体为自然人、企业/单位还是机构经办人；性质未明前不得套用单位客户信用与结算口径。",
        "补录主体性质（个人/企业/机关事业单位/其他）及证件类型与号码；性质与证件类型一致并留痕。",
        OWNER_02)
    # 3 联系人与主体关系
    add_c(cid, name, channel, "联系人与主体关系",
        f"dim_customer 无联系人-主体关系字段及取值；cust_type=其他；cust_short_name=「{short}」；表内未登记本人/经办人/采购/代收等关系；V2.3 行动卡注明「联系人≠交易主体」。",
        "联系人与主体关系未登记；现有记录仅能证明有一位联系人留存联系方式，不能证明其即主体本人或获授权代表主体。",
        "补登联系人与主体关系（本人/法定代表人/经办人/采购联系人等）及关系证明材料；关系变更留痕。",
        OWNER_02)
    # 4 编号一致性
    add_c(cid, name, channel, "编号一致性",
        f"cust_id={cid} 在 dim_customer、C_客户分层候选表、fact_order 记录一致；opp_id={opp}（追溯自 V2.2 D_客户增长机会池）；fact_order.opp_id 行内留空，商机-订单为派生追溯，非表内直连；parent_cust_id 空、merge_flag=N。",
        "表内客户键当前一致（事实）；主体归并裁决后编号映射待回填；商机-订单关联非表内直连。",
        "完成同名/跨渠道归并裁决后回填 parent_cust_id 与编号映射；补 fact_order 与商机号的表内关联；05杨炒锅维护台账。",
        OWNER_05)
    # 5 历史订单归属
    add_c(cid, name, channel, "历史订单归属",
        f"fact_order 有效口径（deliver_status≠已取消）{a['valid_n']} 笔，金额 {a['valid_amt']:.2f} 元，最近成交 {a['last'] or '无'}；{a['line_p']} 单有明细、{a['line_a']} 单无明细；订单当前挂在联系人 cust_id 下。",
        "成交记录归属主体须待主体核验确认后回填；历史成交≠当前采购意向；无明细单采购结构为下限，不得据此推断品类与用量。",
        "主体核验通过后确认订单归属主体并回填台账；无明细单经授权补拉明细后复核；归属变更保留原始记录留痕。",
        OWNER_05)
    # 6 联系方式来源
    add_c(cid, name, channel, "联系方式来源",
        f"dim_customer.cust_short_name=「{short}」（{phone_kind(short)}）；data_source=「G采通」；fact_order.data_source=「G采通」；原始采集凭证、号码归属与留存授权未在内部档案留档。",
        "号码在档、来源链路可追溯至 G采通订单档案；但采集来源凭证、号码归属与留存授权未留档；尚不能区分收货联系人号码与授权沟通号码。",
        "补录联系方式采集来源、采集时间与原始凭证；核验号码归属与在档依据；区分收货联系人号码与授权沟通号码。",
        OWNER_02)
    # 7 联系方式使用权限
    add_c(cid, name, channel, "联系方式使用权限",
        "内部档案无任何触达/使用授权记录；fact_follow_task、fact_opportunity、fact_hist_purchase、fact_alert 均为空表；V2.3/V2.4 审批单均为待审批，无已授权结论。",
        "无证据不填授权状态：当前不具备使用该号码触达客户的授权依据；未授权不得外呼/发短信/微信/邮件，不得将号码用于报价或营销。",
        "取得主体（或授权联系人）明确触达授权并按渠道（邮件/短信/微信/外呼）逐项留痕；授权范围、期限、撤回条件登记；经 00杨炒饭审批通过后方可使用。",
        OWNER_02_00)
    # 8 数据来源
    add_c(cid, name, channel, "数据来源",
        "dim_customer.data_source=「G采通」；fact_order.data_source=「G采通」；C/D 表证据来源标注 V2.1 底座表；evidence_level=「待核实」；原始接口/录入凭证未在本环境留档。",
        "来源标注在档、链路可回溯至 V2.1 底座与 V2.2 派生表；但原始导出快照/接口记录未留档，底座证据级别仍为待核实，来源真实性未完成核验。",
        "留存 G采通原始导出快照/接口记录与录入时间；复核来源字段与原始凭证一致；证据级别随补证更新。",
        OWNER_05)
    # 9 数据质量
    add_c(cid, name, channel, "数据质量",
        f"有效单 {a['valid_n']} 笔状态拆分：{status_split_str(a)}；{a['line_a']} 笔无明细；同名「{name}」共 {dup_n} 条；{city_note}；质量缺陷状态均为待处理/待补缺。",
        "同名存在归并混淆风险，裁决前不并码、不合并复购与金额；在途单履约待签收；无明细单为数据缺口。",
        "同名归并核对并裁决；无明细单经授权补拉；在途单跟踪签收；地址/字典复核；质量缺陷闭环后更新台账状态。",
        OWNER_05)

# ---------- 分组核验行（其余联系人） ----------
title_ids = [r["cust_id"] for r in dim if is_title(r["cust_name"])]
dup_member_ids = [cid for ids in dup_names.values() for cid in ids]
mask_ids_sorted = sorted(mask_set)
remark_ids = [r["cust_id"] for r in dim if REMARK_RE.search(r["cust_name"]) or "*" in r["cust_name"]]
org_ids = [r["cust_id"] for r in dim if ORG_RE.search(r["cust_name"])]

def group_row(gid, gname, cnt, evidence, block, fix, owner, sample):
    global seq
    seq += 1
    c_rows.append({
        "核验编号": f"V25-E-{seq:03d}",
        "contact_id": gid,
        "暂定名称": gname,
        "渠道": "JW/JD 汇总",
        "核验项": f"分组主体核验（{gname}）",
        "现状证据": evidence,
        "核验结论": "待核验",
        "阻断或疑点": block,
        "补证要求": fix,
        "责任岗位": owner,
        "证据索引": EV_BASE,
    })
    return sample

group_row("GRP-TITLE-01", "称谓名类（X先生/X女士）", len(title_ids),
    f"共 {len(title_ids)} 户联系人名称为「姓氏+先生/女士」泛称（样例：" + "、".join(
        next(r["cust_name"] for r in dim if r["cust_id"] == x) for x in title_ids[:5]) + "）；非主体全称，不能据此认定自然人姓名或单位名称。",
    "称谓名不构成主体名称证据；不得按称谓建档为单位客户或推断法定姓名。",
    "结合合同/证件/收货凭证补录主体全称；称谓仅作联系人备注保留。",
    OWNER_02, "")

group_row("GRP-DUPNAME-02", "全名重名类（同名组）", len(dup_member_ids),
    f"共 {len(dup_member_ids)} 户、{len(dup_names)} 个同名组（样例组：" + "、".join(
        f"{k}×{len(v)}" for k, v in sorted(dup_names.items(), key=lambda kv: -len(kv[1]))[:5]) + "）；同名不构成同一主体证据。",
    "同名组内存在归并混淆风险；裁决结案前不并码、不合并复购与金额。",
    "逐组核验主体全称/证件号/关系/联系方式归属；取得区分证据后再裁决并码。",
    OWNER_02, "")

group_row("GRP-MASK-03", "掩码电话类", len(mask_ids_sorted),
    f"共 {len(mask_ids_sorted)} 户联系方式为掩码/占位号码（样例：" + "、".join(
        next(r["cust_short_name"] for r in dim if r["cust_id"] == x) for x in mask_ids_sorted[:5]) + "）；明文不可得。",
    "掩码号不参与跨渠道并码，不作为查重/归并依据；联系方式可用性无法核验。",
    "经授权补全明文号码及归属；补全前不得据掩码号触达或并码。",
    OWNER_02, "")

group_row("GRP-NOLINE-04", "无明细类（有效单缺明细）", len(all_no_line),
    f"共 {len(all_no_line)} 户全部有效单均无订单明细；另有 {len({cid for cid,a in agg.items() if a['line_a']>0})} 户含至少一笔无明细单；明细缺口锚点 2,044 笔（全 JW）。",
    "无明细单采购结构为下限，不得据此推断品类、用量与供货匹配；明细缺口未补前相关分析结论标待核验。",
    "经授权补拉订单明细；明细回填后复核采购结构与品类口径。",
    OWNER_05, "")

group_row("GRP-REMARK-05", "名称掩码/夹带备注类", len(remark_ids),
    f"共 {len(remark_ids)} 户名称含「*」掩码、尾随编号/分机号或括号备注（样例：" + "、".join(
        next(r["cust_name"] for r in dim if r["cust_id"] == x) for x in remark_ids[:5]) + "）；备注与尾随数字不入归并键。",
    "名称清洗规则未固化前，夹带内容可能造成查重与归并误判。",
    "05杨炒锅沉淀名称清洗规则（备注/分机/尾注剥离）；清洗后回标暂定名并复核重名组。",
    OWNER_05, "")

group_row("GRP-ORG-06", "疑似机构/部队名称类", len(org_ids),
    f"共 {len(org_ids)} 户名称含公司/集团/部队/中心/食堂/营房等机构字样（样例：" + "、".join(
        next(r["cust_name"] for r in dim if r["cust_id"] == x) for x in org_ids[:5]) + "）；主体身份待核验。",
    "不得直接按单位名建交易主体；部队番号/法人单位隶属关系未核前禁止按名称并码。",
    "补录证件号/统一社会信用代码、驻地与隶属关系；核验通过前主体性质保持待核验。",
    OWNER_02, "")

with io.open(os.path.join(OUT, "C_客户主体核验清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=C_HEADER)
    w.writeheader()
    w.writerows(c_rows)

# =====================================================================
# 4) 归并裁决清单.csv
# =====================================================================
MG_HEADER = ["组编号", "接触名称", "涉及contact_id清单", "记录数", "疑似类型", "区分证据现状",
             "裁决结论", "待补证据", "责任岗位", "备注"]
mg_rows = []
mg_seq = 0

def add_mg(name, ids, mtype, evidence, verdict, fix, note):
    global mg_seq
    mg_seq += 1
    mg_rows.append({
        "组编号": f"V25-MG-{mg_seq:03d}",
        "接触名称": name,
        "涉及contact_id清单": "；".join(ids),
        "记录数": str(len(ids)),
        "疑似类型": mtype,
        "区分证据现状": evidence,
        "裁决结论": verdict,
        "待补证据": fix,
        "责任岗位": "02杨炒粉·客户研究员；05杨炒锅·数据台账专员",
        "备注": note,
    })

FIX_MERGE = "主体全称+证件号/统一社会信用代码；联系人与主体关系证明；联系方式归属；同址/同号佐证；02杨炒粉复核、05杨炒锅台账登记。"
NOTE_NOEVID = "无证据不并码；裁决结案前保留分立编号与分立复购/金额统计。"

# 568 同名组
for name, ids in sorted(dup_names.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    add_mg(name, ids, "同名",
        "同姓名；无主体全称/证件号/联系人关系/联系方式归属证据；归并键未完全命中，分立建档。",
        "待裁决", FIX_MERGE, NOTE_NOEVID)

# 9 同号组
for phone, ids in sorted(dup_phones.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    add_mg(f"同号 {phone}", ids, "同号",
        "同一明文联系方式挂多个 contact_id；是否同一主体、经办人或代收点待核；单字段同号不构成并码依据。",
        "待裁决", FIX_MERGE, NOTE_NOEVID)

# 322 掩码记录
for cid in mask_ids_sorted:
    r = next(x for x in dim if x["cust_id"] == cid)
    add_mg(r["cust_name"], [cid], "掩码",
        f"手机号掩码/占位（{r['cust_short_name']}），明文不可得；掩码号不参与跨渠道并码，不作为查重/归并依据。",
        "不得归并", "经授权补全明文号码、归属与留存授权后重新核验归并可能性。",
        "掩码/占位号禁止据此并码；待明文补全后重评。")

# 跨渠道/跨记录线索：继承 V2.1 归并待核验清单（可溯源）
V21_VERDICT = {"待核验": "待裁决", "疑似重复": "存疑", "一致": "不得归并"}
for m in v21_merge:
    hid = m["核验编号"]
    if hid in ("V21-S01",) or hid.startswith("V21-1"):
        continue  # 汇总性/全量口径行，不入逐组裁决
    token_ids = re.findall(r"CUST-V2-\d+", m["客户编号"])
    member_n = len(token_ids) if token_ids else 1
    add_mg(m["联系人姓名"] or "（见线索）",
           [m["客户编号"]], "跨渠道",
           m["依据原文"], V21_VERDICT.get(m["核验结论"], "待裁决"),
           m["建议处置"], f"溯源：V2.1 {hid}；{m['归并键']}")
    mg_rows[-1]["记录数"] = str(member_n)

with io.open(os.path.join(OUT, "归并裁决清单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=MG_HEADER)
    w.writeheader()
    w.writerows(mg_rows)

# =====================================================================
# 统计快照（供 MD 与自检使用）
# =====================================================================
stats = {
    "base_date": BASE_DATE,
    "dim_rows": len(dim),
    "entity_rows": len(entity_rows),
    "relation_rows": len(rel_rows),
    "c_list_rows": len(c_rows),
    "c_list_ten": len(ten) * 9,
    "c_list_groups": 6,
    "merge_rows": len(mg_rows),
    "merge_same_name_groups": len(dup_names),
    "merge_same_name_members": len(dup_member_ids),
    "merge_same_phone_groups": len(dup_phones),
    "merge_same_phone_members": len({x for v in dup_phones.values() for x in v}),
    "merge_mask_records": len(mask_ids_sorted),
    "merge_cross_channel": sum(1 for x in mg_rows if x["疑似类型"] == "跨渠道"),
    "valid_orders": sum(1 for o in order if o["deliver_status"] != "已取消"),
    "cancel_orders": sum(1 for o in order if o["deliver_status"] == "已取消"),
    "valid_amount": round(sum(float(o["order_amt"] or 0) for o in order if o["deliver_status"] != "已取消"), 2),
    "title_contacts": len(title_ids),
    "dup_member_contacts": len(dup_member_ids),
    "mask_contacts": len(mask_ids_sorted),
    "no_line_contacts": len(all_no_line),
    "remark_contacts": len(remark_ids),
    "org_contacts": len(org_ids),
    "jd_customers": sum(1 for a in agg.values() if "JD" in a["channels"]),
    "jw_customers": sum(1 for a in agg.values() if "JW" in a["channels"]),
    "ten": ten,
    "risk_tag_dist": dict(collections.Counter(t for e in entity_rows for t in e["风险状态"].split("；") if t)),
}
with io.open(os.path.join(V25, "08_证据索引", "wp1", "wp1_stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=1)

print("BUILD OK")
print(json.dumps(stats, ensure_ascii=False, indent=1))
