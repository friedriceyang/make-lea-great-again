# -*- coding: utf-8 -*-
"""02杨炒粉：标讯-客户匹配草稿生成（内部研究，不写 ops.db，不联网补采）。
输入：inquiry_collect_20261203.json / customer_roster_20261203.json / customer_strategy_20261203.json
输出：cust_inq_match_draft_20261203.json
"""
import json, os, collections

BASE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        return json.load(f)

inq = load("inquiry_collect_20261203.json")
roster = load("customer_roster_20261203.json")["customers"]
strategy = load("customer_strategy_20261203.json")["customers"]

WEB = {x["inq_id"]: x for x in inq["web_collected"]}
EXISTING = inq["existing_filtered"]  # 170 条 CRCC 工程标段，整体 M0，不进分组 Top5

THIN = {c["name"] for c in roster if c.get("roster_status") == "名单新增·薄样本"}
NODEAL = {c["name"] for c in roster if c.get("roster_status") == "名单新增·暂无成交"}

# 显式匹配决策（geo/category/history 三维，三态分离）。
# level: M1 强匹配(≥2维命中且有本地事实依据) / M2 弱匹配(单维或标签相似，推断/待核实)
# evidence: 事实=台账/v37成交记录直接支撑；推断=标签/相邻品类推理；待核实=主体未核验/样本薄/迹象不足
MATCHES = {
    "北京浩元优量科技有限公司": [
        {"inq": "WEB-20261203-009", "level": "M1",
         "geo": "命中：台账属地北京/北京，与标讯北京/北京重叠（事实：roster 登记属地）",
         "category": "命中：v37 历史成交含户外 30 单，与户外劳保（个人防护装备）同类（事实：v37 cats）",
         "history": "命中：台账 499 单/复购 498，v37 去重 512 单/53.02 万元，最近成交 2026-11-30（事实：台账+v37）",
         "reason": "推理链：属地北京一致 → v37 户外品类有 30 单历史成交 → 台账/v37 复购体量在 96 户中居前；故户外劳保标讯与该客户历史品类、属地双命中。注意：标讯为国家消防救援局公开招标储备装备，客户为分销/链路主体，能否供货、资质与授权待核，本匹配不构成可投或成交判断。",
         "evidence": "事实"},
        {"inq": "WEB-20261203-010", "level": "M1",
         "geo": "命中：台账属地北京/北京，与标讯北京/北京重叠（事实：roster 登记属地）",
         "category": "命中：v37 历史成交含 3C数码 126 单，与 3C数码（视频会议设备）同类（事实：v37 cats）",
         "history": "命中：台账 499 单/复购 498，v37 去重 512 单/53.02 万元，最近成交 2026-11-30（事实：台账+v37）",
         "reason": "推理链：属地北京一致 → v37 3C数码 126 单历史成交 → 复购体量充分；3C 数码标讯与客户历史品类、属地双命中。注意：标讯为视频会议终端/录播/MCU 等专业设备，客户历史 3C 成交是否覆盖该子类、品牌授权与供货能力待核，不构成可投或成交判断。",
         "evidence": "事实"},
    ],
    "广州铭轩文化科技有限公司": [
        {"inq": "WEB-20261203-006", "level": "M1",
         "geo": "命中：台账属地广东/广州，与标讯广东/广州重叠（事实：roster 登记属地）",
         "category": "推断：v37 历史成交含居家 1 单，居家日用与饭堂清洁/日杂用品属相邻品类；由居家历史单推及清洁日杂，子类对应待核实",
         "history": "命中：台账 14 单/复购 13，v37 去重 7 单/1.31 万元，最近成交 2026-08-10（事实：台账+v37）",
         "reason": "推理链：属地广州一致 → v37 有居家品类历史成交 → 台账有复购记录；居家日用标讯与客户属地、历史相邻品类命中。注意：标讯为海关饭堂清洁用品配送，客户历史居家单是否含清洁/日杂用品未核到明细，品类贴合度与供货资质待核，不构成可投或成交判断。",
         "evidence": "推断"},
    ],
    "北京铭邦科技有限公司": [
        {"inq": "WEB-20261203-001", "level": "M2",
         "geo": "命中：台账属地北京/北京，与标讯北京/北京重叠（事实：roster 登记属地）",
         "category": "推断：top_l2=办公（后保物资），与办公纸品/耗材同属办公保障大类；标签层面相似，未核到复印纸/纸品成交记录",
         "history": "弱：台账 10 单/复购 9，但 v37 去重单 0，缺办公纸品历史品类证据",
         "reason": "推理链：属地北京一致 → 客户品类标签为办公，与复印纸集采大类相邻；但 v37 无去重成交、无纸品历史单，品类贴合仅停留在标签层。标讯为税务系统复印纸入围集采（预算 0、按最高限价分包），客户是否具备入围资质与纸品供货渠道待核，本轮仅作观察型匹配。",
         "evidence": "待核实"},
    ],
    "吉林省瀚汇高科有限责任公司": [
        {"inq": "WEB-20261203-002", "level": "M2",
         "geo": "命中：台账属地吉林（city 未知），与标讯吉林省/吉林市省级属地重叠；市级城市未登记，城市层未命中",
         "category": "推断：top_l2=办公（后保物资），与办公纸品/耗材大类相邻；标签相似，无纸品成交明细",
         "history": "弱：台账仅 1 单/复购 0，v37 去重单 0，样本薄、缺纸品历史证据",
         "reason": "推理链：省级属地吉林一致 → 办公品类标签相邻；但台账单量 1、v37 无成交、城市未知，历史与品类证据均不足。标讯为舒兰市复印纸批量集采，客户主体资质、属地匹配与纸品供货能力待核，本轮仅作观察型匹配，不出成交型结论。",
         "evidence": "待核实"},
    ],
    "哈尔滨合智创达科技发展有限公司": [
        {"inq": "WEB-20261203-005", "level": "M2",
         "geo": "命中：台账属地黑龙江/哈尔滨，与标讯黑龙江省/哈尔滨市重叠（事实：roster 登记属地）",
         "category": "推断：top_l2=办公（行业物资），与办公用品/耗材大类相邻；标签相似，无耗材纸品成交明细",
         "history": "弱：台账 3 单/复购 2，v37 去重单 0，样本薄、缺办公耗材历史品类证据",
         "reason": "推理链：属地哈尔滨一致 → 办公品类标签相邻；但 v37 无去重成交、台账单量少，品类与复购证据不足。标讯为省公安厅办公用品耗材询价，客户供货资质、耗材渠道与历史中标记录待核，本轮仅作观察型匹配。",
         "evidence": "待核实"},
    ],
    "石家庄点云网络科技有限公司": [
        {"inq": "WEB-20261203-008", "level": "M2",
         "geo": "命中：台账属地河北/石家庄，与标讯河北省/石家庄市重叠（事实：roster 登记属地）",
         "category": "推断：v37 历史成交含户外 1 单，与户外劳保（安全帽/防护服/手套/防护鞋）相邻；仅 1 单，劳保子类对应待核实",
         "history": "弱：台账 3 单/复购 2，v37 去重 1 单/0.13 万元，最近成交 2026-06-12，样本薄",
         "reason": "推理链：属地石家庄一致 → v37 有 1 单户外历史成交 → 与劳保防护大类相邻；但历史样本仅 1 单、非劳保专用品类。标讯为省应急管理厅执法装备公开招标（分包限价高），客户劳保品类授权、装备资质与供应能力待核，本轮仅作观察型匹配。",
         "evidence": "待核实"},
    ],
    "北京安天启天科技有限公司": [
        {"inq": "WEB-20261203-009", "level": "M2",
         "geo": "命中：台账属地北京/北京，与标讯北京/北京重叠（事实：roster 登记属地）",
         "category": "推断：v37 历史成交含户外 1 单，与户外劳保（个人防护装备）相邻；仅 1 单，防护装备子类对应待核实",
         "history": "弱：台账 8 单/复购 7，v37 去重 4 单/4.36 万元，最近成交 2026-11-15，户外仅 1 单",
         "reason": "推理链：属地北京一致 → v37 户外 1 单相邻劳保大类；户外样本占比低，品类贴合证据不足。标讯为国家消防救援局储备装备公开招标，客户防护装备资质、授权与供货能力待核，本轮仅作观察型匹配。",
         "evidence": "待核实"},
    ],
}

# 现有 170 条整体 M0 的说明（工程大宗标段，对我方分销客户无供货证据，不硬配）
EXISTING_NOTE = ("现有 170 条（existing_filtered，src=crcc）为中铁建/工程局预购比价单与工程物资标段"
                 "（其他 160、工程物资 10），属工程大宗物资；与我方五品类（办公纸品/耗材、3C数码、居家日用、"
                 "户外劳保、工业品小件）无直接匹配证据，台账亦无对上述工程标段的供货记录，本轮统一记 M0，"
                 "不进入任何客户分组 Top5。")

def blank_note(c):
    name = c["name"]
    if name in THIN:
        return ("薄样本验证户：v37 仅少量成交、未入 customers 台账，样本薄、置信度低；本轮 10 条联网标讯中"
                "无两类以上证据命中，缺台账复购样本、主体资质核验与同品类历史证据。仅作观察验证，样本补齐前"
                "不定级、不出成交型/可投结论。")
    if name in NODEAL:
        return ("名单新增·暂无成交户：台账无成交记录，缺历史采购品类与复购证据；本轮标讯无属地+品类+历史两类"
                "以上命中。仅作观察验证，需先补主体核验、资质与需求品类，不进入成交型开发。")
    return ("本轮 10 条联网有效标讯中，无属地（geo）+品类（category）+历史（history）两类以上命中；"
            "现有 170 条 CRCC 工程标段整体 M0 未硬配。缺对应属地标讯或同品类历史成交证据，暂不形成匹配；"
            "后续若补到同省/同品类标讯或台账品类记录，再行复核。")

matches = {}
for c in roster:
    name = c["name"]
    grade = strategy.get(name, {}).get("grade", "待评定")
    items = []
    for m in MATCHES.get(name, []):
        w = WEB[m["inq"]]
        level = m["level"]
        evidence = m["evidence"]
        # 硬规则：薄样本/暂无成交户最高 M2，且 evidence 不得为「事实」支撑成交判断
        if name in THIN or name in NODEAL:
            level = "M2"
            if evidence == "事实":
                evidence = "待核实"
        items.append({
            "inq_id": w["inq_id"],
            "source": "web",
            "title": w["name"],
            "buyer": w["buyer"],
            "province": w.get("province", ""),
            "cat_key": w.get("cat_key", ""),
            "budget": w.get("budget", 0),
            "deadline": w.get("deadline", ""),
            "deadline_type": w.get("deadline_type", ""),
            "level": level,
            "dims": {
                "geo": m["geo"],
                "category": m["category"],
                "history": m["history"],
            },
            "reason": m["reason"],
            "evidence": evidence,
        })
    # 强匹配在前（M1 优先），同级保持清单顺序
    items.sort(key=lambda x: 0 if x["level"] == "M1" else 1)
    if any(i["level"] == "M1" for i in items):
        state = "已匹配"
    elif items:
        state = "弱匹配"
    else:
        state = "无匹配证据"
    entry = {
        "cust_id": c.get("cust_id", ""),
        "grade": grade,
        "match_state": state,
        "items": items,
    }
    if state == "无匹配证据":
        entry["empty_note"] = blank_note(c)
    matches[name] = entry

out = {
    "meta": {
        "generated_at": "2026-12-03",
        "owner": "杨帆",
        "basis": "01采集清单(existing_filtered 170 + web_collected 10；web_leads 11 条线索层不计入) + roster 96 户 + strategy 96 户；三态分离（事实/推断/待核实）",
        "note": "匹配为内部研究结论，不构成可投/成交判断；对外联系、报价、投标、承诺供货/价格/交期均须授权。标讯字段一律取自采集清单原文，未补采、未编号。",
        "existing_m0_note": EXISTING_NOTE,
        "rules": {
            "M1": "geo+category+history 至少两类命中且有本地事实依据",
            "M2": "仅单维相似或标签/相邻品类推断，标【推断】/【待核实】",
            "M0": "无对应证据（工程大宗标段对我方分销客户、历史无供货证据），不进分组 Top5",
        },
    },
    "matches": matches,
}

out_path = os.path.join(BASE, "cust_inq_match_draft_20261203.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# 统计回传
state_dist = collections.Counter(v["match_state"] for v in matches.values())
lvl = collections.Counter(i["level"] for v in matches.values() for i in v["items"])
src = collections.Counter(i["source"] for v in matches.values() for i in v["items"])
matched_inq = sorted({i["inq_id"] for v in matches.values() for i in v["items"]})
print("customers:", len(matches))
print("state:", dict(state_dist))
print("level:", dict(lvl))
print("source:", dict(src))
print("matched web inq:", len(matched_inq), matched_inq)
print("thin:", len(THIN), "nodeal:", len(NODEAL))
print("out:", out_path)
