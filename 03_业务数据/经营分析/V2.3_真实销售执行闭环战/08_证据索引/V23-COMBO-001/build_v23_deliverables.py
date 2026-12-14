# -*- coding: utf-8 -*-
"""V2.3 交付物生成：C 组合行动卡(md/csv) + F 供货核验清单(csv)。只读底座，标准库。"""
import csv, os, io, json, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析"
V21 = os.path.join(BASE, r"V2.1_单源真实订单数据接入突破战\02_迁入数据表")
V22 = os.path.join(BASE, "V2.2_真实经营诊断与增长作战战役")
ROOT = os.path.join(BASE, "V2.3_真实销售执行闭环战")
DIR_C = os.path.join(ROOT, "03_商品组合试点")
DIR_F = os.path.join(ROOT, "04_供货核验")
WORK = os.path.dirname(os.path.abspath(__file__))

RES = json.load(io.open(os.path.join(WORK, "v23_combo_result.json"), encoding="utf-8"))


def read_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


orders = {r["order_id"]: r for r in read_csv(os.path.join(V21, "fact_order.csv"))}
sku_dim = {r["sku_id"]: r for r in read_csv(os.path.join(V21, "dim_sku.csv"))}
cust_dim = {r["cust_id"]: r for r in read_csv(os.path.join(V21, "dim_customer.csv"))}

ANCHORS = ["SKU-JW-1070601060000000000", "SKU-JW-1080414050000000000",
           "SKU-JW-1070508010000000000", "SKU-JW-1090409990000000000"]
COOC = ["SKU-JW-1090602010000000000", "SKU-JW-1090424080000000000",
        "SKU-JW-1090407030000000000", "SKU-JW-1040103020000000000"]
ORDER = ANCHORS + COOC
TNAME = {sid: RES["per_sku"][sid]["sku_name"] for sid in ORDER}
COMBO_NO = "V23-COMBO-001"

# 组合内共现对（用于每 SKU 共现对象）
pairs = RES["pairs"]
cooc_obj = collections.defaultdict(list)
for (ab), info in pairs.items():
    a, b = ab.split("|")
    cooc_obj[a].append((TNAME[b], info["cnt"]))
    cooc_obj[b].append((TNAME[a], info["cnt"]))
for k in cooc_obj:
    cooc_obj[k].sort(key=lambda x: -x[1])

# 客户 opp 映射（D 池）
dpool = read_csv(os.path.join(V22, r"03_客户增长机会\D_客户增长机会池.csv"))
cust_opp = collections.defaultdict(list)
for r in dpool:
    cust_opp[r["cust_id"]].append(r["opp_id"])

# 证据订单补充 order_amt / 组内行次
ev = RES["anchor_cooc_evidence"]
line_cnt_by_order = collections.defaultdict(lambda: collections.Counter())
for sid, v in RES["per_sku"].items():
    for d in v["line_detail"]:
        line_cnt_by_order[d["order_id"]][sid] += 1

EVID_IDX = ("fact_order_line.csv（V2.1 底座，有效口径行，deliver_status≠已取消）；"
            "fact_order.csv（V2.1 底座，订单状态/客户/日期/订单金额）；"
            "dim_sku.csv（V2.1 底座）；dim_customer.csv（V2.1 底座）；"
            "v22_sku_snapshot.csv、G_商品增长机会池.csv、D_客户增长机会池.csv（V2.2）")

# ============ C CSV ============
csv_c = os.path.join(DIR_C, "C_JW商品组合行动卡.csv")
header_c = ["组合编号", "sku_id", "sku_name", "渠道", "锚点/共现角色", "有效行次",
            "涉及订单数", "关联客户数", "同单共现对象", "共现订单号摘要", "供货核验状态",
            "数据可信度", "前置条件", "风险", "证据索引"]

rows_c = []
for sid in ORDER:
    p = RES["per_sku"][sid]
    role = "锚点" if sid in ANCHORS else "共现"
    cooc_str = "；".join(f"{n}({c}次)" for n, c in cooc_obj[sid])
    orders_str = "、".join(p["order_ids"])
    credibility = ("事实：有效行次/涉及订单/关联客户/行金额/销量可由 fact_order_line 复算，"
                   "与 V2.2 v22_sku_snapshot、G 池一致；推断：组合搭售线索为规则派生；"
                   "待核实：客户主体、品类归属、计量单位、库存/授权/资质/履约")
    pre = ("①04 核验库存数/供货渠道/授权书/资质/履约周期（当前全部待核验，不做供货承诺）；"
           "②客户主体核验（单位抬头，联系人≠主体，未授权不触达）；③品类主数据与单位补录；"
           "④供货核实前不出报价、不出捆绑/交期承诺")
    risk = ("共现次数≠采购意向；JW 2,044 有效单无明细，共现/覆盖为下限；"
            "同单同 SKU 多行（含 88 条字段完全一致重复行，余为数量/单价各异多行，去重口径待质检裁决）；"
            "单位缺失；品牌/规格/供货价/限价主数据空；成本未授权不算毛利")
    rows_c.append([COMBO_NO, sid, TNAME[sid], "JW", role, p["valid_lines"],
                   p["valid_order_cnt"], p["valid_cust_cnt"], cooc_str, orders_str,
                   "待核验（无真实库存/授权/资质/履约证据，不做供货承诺）",
                   credibility, pre, risk, EVID_IDX])

with io.open(csv_c, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(header_c)
    w.writerows(rows_c)

# ============ C MD ============
md = []
md.append("# C · JW 工程耗材商品组合行动卡（V23-COMBO-001）")
md.append("")
md.append("- 基准日：2026-11-28（周六，UTC+8）｜口径：有效订单（deliver_status≠已取消）；行口径金额≠订单销售额；共现≠采购意向")
md.append("- 出品岗位：06杨炒勺·证据复核 ／ 03杨炒饼·组合策略 ／ 04杨炒蛋·供货核验登记")
md.append("- 渠道：JW（军网 / G采通）｜试点组数：1 组 ｜ SKU：8（锚点 4 + 同组共现 4）")
md.append("- 红线：供货核实前不出报价、不出捆绑/交期承诺；客户主体未核验，仅列线索不触达；成本未授权不算毛利。")
md.append("")

md.append("## 一、组合 SKU 清单（有效口径，fact_order_line 复算）")
md.append("")
md.append("| 角色 | sku_id | 商品名称 | 有效行次 | 涉及订单数 | 关联客户数 | 行金额(元) | 销量 | 首单 | 最近成交 |")
md.append("|---|---|---|---:|---:|---:|---:|---:|---|---|")
for sid in ORDER:
    p = RES["per_sku"][sid]
    role = "锚点" if sid in ANCHORS else "共现"
    md.append(f"| {role} | {sid} | {TNAME[sid]} | {p['valid_lines']} | {p['valid_order_cnt']} | "
              f"{p['valid_cust_cnt']} | {p['line_amt']:,.2f} | {p['qty']:,} | {p['first_date']} | {p['last_date']} |")
md.append("")
md.append("> 行金额为行口径合计，不等于订单销售额；销量因计量单位缺失（本组合 752 行单位全空）仅作参考。")
md.append("")

md.append("## 二、共现订单证据（锚点 × 共现同单出现，可回溯 fact_order_line / fact_order）")
md.append("")
md.append(f"组合内任一目标 SKU 出现的有效订单共 **{RES['meta']['target_order_cnt']}** 单；其中锚点与共现品同单出现 **{RES['meta']['anchor_cooc_evidence_cnt']}** 单，"
          f"仅锚点同单 **{RES['meta']['anchor_only_order_cnt']}** 单。")
md.append("")
md.append("| 订单号 | 时间 | 客户 cust_id | 交付状态 | 组合内命中 SKU | 订单内 SKU 数 | 订单金额 order_amt(元) |")
md.append("|---|---|---|---|---|---:|---:|")
for e in ev:
    o = orders[e["order_id"]]
    md.append(f"| {e['order_id']} | {e['date']} | {e['cust_id']} | {e['status']} | "
              f"{'、'.join(e['target_names'])} | {e['all_sku_cnt']} | {float(o['order_amt'] or 0):,.2f} |")
md.append("")
md.append("- 订单金额为 fact_order.order_amt（DEAL 口径）；行明细金额见 fact_order_line，两者口径不同，不可互相替代。")
md.append("- 每条命中均有对应 line_id 可在 fact_order_line 回溯；同单同 SKU 存在多行（数量/单价/金额各异），去重口径待数据质检裁决。")
md.append("")

md.append("### 组合内同单共现次数（对 SKU 维度，订单去重）")
md.append("")
md.append("| SKU A | SKU B | 同单次数 | 订单号 |")
md.append("|---|---|---:|---|")
for ab, info in sorted(pairs.items(), key=lambda kv: -kv[1]["cnt"]):
    a, b = ab.split("|")
    md.append(f"| {TNAME[a]} | {TNAME[b]} | {info['cnt']} | {'、'.join(info['orders'])} |")
md.append("")

md.append("## 三、关联客户类型（同组订单对应 cust_id；单位抬头线索，主体待核验，不触达）")
md.append("")
md.append("| cust_id | 抬头名称（C 表） | 客户类型 | 省/市 | 组内订单数 | 组内订单号 | 全部有效单 / 有效订单金额 | 关联 opp_id（V2.2 D 池） | 主体状态 |")
md.append("|---|---|---|---|---:|---|---|---|---|")
for c in RES["customers"]:
    oc = orders and [o for o in orders.values() if o["cust_id"] == c["cust_id"]]
    ov = [o for o in oc if o["deliver_status"] != "已取消"]
    oamt = sum(float(o["order_amt"] or 0) for o in ov)
    opps = "、".join(cust_opp.get(c["cust_id"], []))
    md.append(f"| {c['cust_id']} | {c['cust_name']} | {c['cust_type']} | {c['province']}/{c['city']} | "
              f"{c['target_order_cnt']} | {'、'.join(c['order_ids'])} | {len(ov)} 单 / {oamt:,.2f} | {opps} | 未核验（待核实） |")
md.append("")
md.append("- 三户均为吉林长春热力/物业类单位抬头，cust_type=其他、cust_tier 空、evidence_level=待核实；联系人口径不等于客户主体，"
          "全称/证件号/联系人关系均无证据，本轮仅作线索登记，不做外呼/邮件/微信等触达。")
md.append("- CUST-V2-0060、CUST-V2-0136、CUST-V2-0041 即规格 3.4 列明的单位抬头线索，主体待核验。")
md.append("")

md.append("## 四、机会判断")
md.append("")
md.append("- **事实**：8 个 SKU 均在 JW 有效明细中成交，4 个锚点行金额与行次居前（空调软管 241,560.93 元 / 314 行次为组内最高）；"
          "10 个有效订单内锚点与共现品重复同单出现，组内核心对（空调软管—防水胶带、空调软管—全孔铝扣板、防水胶带—全孔铝扣板）各同单 9 次。")
md.append("- **推断（规则派生，非需求证据）**：工程耗材场景下存在搭配采购的组合线索，V2.2 G 池已列 P1 组合搭售；"
          "共现频次仅反映历史同单记录，**不代表客户当前采购意向或复购承诺**。")
md.append("- **下限提示**：JW 2,044 个有效单无明细，未进入行级共现统计；本组合的共现次数、客户覆盖与频次均为可观测下限，补齐明细后需重算。")
md.append("- **客户侧**：线索集中于 3 家长春热力/物业单位，单户有效订单金额 16.1 万~32.0 万元（order_amt 口径），但主体与可触达性均未核验。")
md.append("")

md.append("## 五、供货核验状态（04 登记，本轮不做外部核实）")
md.append("")
md.append("| 核验项 | 状态 | 说明 |")
md.append("|---|---|---|")
md.append("| 库存状态 | 待核验 | 无真实库存数证据，未填库存数 |")
md.append("| 供货渠道 | 待核验 | 厂直/经销/代发与供应商归属无证据 |")
md.append("| 授权状态 | 待核验 | 品牌授权书缺失；dim_sku.brand=未披露 |")
md.append("| 资质状态 | 待核验 | 产品检测/认证等资质无证据；品类主数据未建 |")
md.append("| 履约能力 | 待核验 | 履约周期、起订量、可发区域无证据，不承诺交期 |")
md.append("| 价格口径 | 空态待补 | dim_sku.supply_price / price_ceiling 均为空；成本未授权，不算毛利 |")
md.append("")
md.append("> 明细见 `04_供货核验/F_商品供货核验清单.csv`（V23-F-001 起，结论默认「待核验」）。")
md.append("")

md.append("## 六、策略建议（内部准备方案；供货核实前不对外）")
md.append("")
md.append("1. **内部组合梳理**：按「4 锚点 + 4 共现」整理工程耗材搭配备选清单，标注各 SKU 行次/订单/客户证据与共现对次数，供后续核验与方案准备使用。")
md.append("2. **核验优先序**：先推进锚点 4 品（空调软管、全孔铝扣板、防水胶带、防水电线）的库存/授权/资质/履约核验，再核验共现 4 品；核验未过的品不进入任何对外搭售方案。")
md.append("3. **客户侧仅留痕**：对 3 家单位抬头线索登记历史采购节奏与组内订单，待主体核验、联系方式授权后再由 02/03 评估维护动作；本轮不触达。")
md.append("4. **补数联动**：配合 05 推进 JW 明细补缺、品类主数据与单位补录；明细补齐后重算共现与客户覆盖，更新本卡。")
md.append("5. **禁止动作**：供货核实前不出报价、不出捆绑套餐承诺、不承诺交期/库存；不算毛利；不据共现推断客户需求。")
md.append("")

md.append("## 七、前置条件")
md.append("")
md.append("- 04 完成库存数、供货渠道、授权书、产品资质、履约周期五类证据核验并回填 F 清单；")
md.append("- 02 完成客户主体核验（全称/证件号/联系人关系/跨渠道归并），取得触达授权；")
md.append("- 品类归属主数据、计量单位补录完成；价格口径（供货价/限价）经授权后补录；")
md.append("- 任何对外动作（报价/搭售方案/回访）须走审批清单，审批状态为待审批，未授权不执行。")
md.append("")

md.append("## 八、风险")
md.append("")
md.append("- **证据下限风险**：JW 2,044 有效单无明细，共现与覆盖为下限；JD 分页缺口、单位空 7,054 行等已知缺口沿用 V2.2。")
md.append("- **误读风险**：共现统计≠采购意向；行口径金额≠订单销售额；联系人≠客户主体。")
md.append("- **供货风险**：库存/授权/资质/履约均无证据，若未核验即对外承诺搭售或交期，存在缺货、越权授权与履约违约风险。")
md.append("- **主数据风险**：品类未分类（cat_name=其他不匹配）、规格/品牌/单位/供货价/限价空态，商品可比性与成本测算受限。")
md.append("- **数据质量风险**：同单同 SKU 多行含字段完全一致重复行（88 条）与数量/单价各异多行，去重与汇总口径待质检裁决。")
md.append("")

md.append("## 九、证据索引")
md.append("")
md.append(f"- 底座：{EVID_IDX}")
md.append("- 复核脚本与中间结果：`08_证据索引/V23-COMBO-001/analyze_v23.py`、`v23_combo_result.json`（本地产物副本，非底座回写）。")
md.append("- 对账基准：V2.2 `07_数据补缺及质检/v22_sku_snapshot.csv`、`05_商品增长机会/G_商品增长机会池.csv`、"
          "`03_客户增长机会/D_客户增长机会池.csv`（OPP22-C-044/045/046/087/088/089）。")
md.append("- 冻结规格：`V2.3_真实销售执行闭环战/08_证据索引/build_spec_V23.md` 第 3.4、4.2、4.5 节。")
md.append("")

md.append("## 附：与 V2.2 快照/G 池对账")
md.append("")
md.append("| sku_id | 名称 | V23 行次 | Snapshot 行次 | V23 客户 | Snapshot 客户 | V23 行金额 | Snapshot 行金额 | V23 销量 | Snapshot 销量 | 对账 |")
md.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
for r in RES["recon"]:
    match = "一致" if (r["v23_lines"] == r["snap_lines"] and r["v23_cust"] == r["snap_cust"]
                      and abs(r["v23_amt"] - r["snap_amt"]) < 0.01 and r["v23_qty"] == r["snap_qty"]) else "差异，见口径说明"
    md.append(f"| {r['sku_id']} | {r['sku_name']} | {r['v23_lines']} | {r['snap_lines']} | {r['v23_cust']} | "
              f"{r['snap_cust']} | {r['v23_amt']:,.2f} | {r['snap_amt']:,.2f} | {r['v23_qty']} | {r['snap_qty']} | {match} |")
md.append("")
md.append("- 口径差异说明：①Snapshot「订单行次」为有效口径原始行次（含同单多行）；本表另列「涉及订单数」为订单去重口径，二者不等同。"
          "②已取消单内行次已剔除（各 SKU 已取消行次：空调软管 198、全孔铝扣板 105、防水胶带 26、防水电线 4、氧气表 8、LED灯泡 0、插排 0、麻 4）。"
          "③Snapshot「复购订单数」为 V2.2 规则派生字段，本轮未重算。④G 池关联共现中「粘钩」等组合外共现品不在本卡 8 SKU 范围内，未纳入组内对账。")
md.append("")

with io.open(os.path.join(DIR_C, "C_JW商品组合行动卡.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(md))

# ============ F CSV ============
csv_f = os.path.join(DIR_F, "F_商品供货核验清单.csv")
header_f = ["核验编号", "商品编号", "商品名称", "规格", "品牌", "渠道", "库存状态", "供货渠道",
            "授权状态", "资质状态", "履约能力", "核验结论", "前置条件", "风险", "责任岗位",
            "证据索引", "待补证据清单（04 核验用）"]

evidence_checklist = ("①库存数：实时可售库存/批次数量；②供货渠道：厂直/经销/代发及供应商归属；"
                      "③授权状态：品牌/品类授权书及有效期；④资质状态：产品检测报告/认证等按品类要求的资质；"
                      "⑤履约能力：下单到交付周期、最小起订量、可发区域；⑥价格口径：supply_price/price_ceiling（当前空，需授权后补，本轮不算毛利）")

rows_f = []
for i, sid in enumerate(ORDER, start=1):
    d = sku_dim[sid]
    p = RES["per_sku"][sid]
    spec = d["spec"].strip() if d["spec"].strip() else "待核验（dim_sku 规格空）"
    brand = d["brand"].strip() if d["brand"].strip() and d["brand"].strip() != "未披露" else "待核验（品牌未披露）"
    pre = ("04 依证据清单逐项核验并回填库存/渠道/授权/资质/履约；核验通过前不做供货承诺；"
           "客户主体与价格口径另行核验/授权")
    risk = ("库存/授权/资质/履约无证据；品类主数据未建（cat_name=其他不匹配）；单位缺失；"
            "品牌/规格/供货价/限价空态；成本未授权不算毛利；客户主体未核验")
    rows_f.append([f"V23-F-{i:03d}", sid, TNAME[sid], spec, brand, "JW",
                    "待核验", "待核验", "待核验", "待核验", "待核验", "待核验",
                    pre, risk, "04杨炒蛋·订单交付专员", EVID_IDX, evidence_checklist])

with io.open(csv_f, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(header_f)
    w.writerows(rows_f)

print("C CSV:", csv_c, "rows:", len(rows_c))
print("C MD :", os.path.join(DIR_C, "C_JW商品组合行动卡.md"))
print("F CSV:", csv_f, "rows:", len(rows_f))
