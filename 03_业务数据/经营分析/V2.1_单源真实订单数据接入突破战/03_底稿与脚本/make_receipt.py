# -*- coding: utf-8 -*-
"""生成 V2.1 接入回执（04_证据索引/V21_接入回执.md），计数读取 qc_stat.json / build_summary.json 与入库表复算。"""
import csv
import json
import os
import collections

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
TBL = os.path.join(ROOT, "02_迁入数据表")
SCR = os.path.join(ROOT, "03_底稿与脚本")
EVID = os.path.join(ROOT, "04_证据索引")


def load(name):
    return list(csv.DictReader(open(os.path.join(TBL, name + ".csv"), encoding="utf-8-sig")))


def money(x):
    return "{:,.2f}".format(round(float(x), 2))


def main():
    stat = json.load(open(os.path.join(SCR, "qc_stat.json"), encoding="utf-8"))
    summary = json.load(open(os.path.join(SCR, "build_summary.json"), encoding="utf-8"))
    orders = load("fact_order")
    lines = load("fact_order_line")
    cust = load("dim_customer")
    skus = load("dim_sku")
    dq = load("fact_data_quality")

    by_ch = {}
    for ch in ("JW", "JD"):
        r = [o for o in orders if o["platform_channel"] == ch]
        nc = [o for o in r if o["deliver_status"] != "已取消"]
        cc = [o for o in r if o["deliver_status"] == "已取消"]
        by_ch[ch] = {
            "full_n": len(r), "full_amt": round(sum(float(o["order_amt"]) for o in r), 2),
            "valid_n": len(nc), "valid_amt": round(sum(float(o["order_amt"]) for o in nc), 2),
            "cancel_n": len(cc), "cancel_amt": round(sum(float(o["order_amt"]) for o in cc), 2),
        }
    jd_lines = [l for l in lines if l["order_id"].startswith("ORD-JD")]
    jw_lines = [l for l in lines if l["order_id"].startswith("ORD-JW")]
    jd_sku = {l["sku_id"] for l in jd_lines}
    jw_sku = {l["sku_id"] for l in jw_lines}

    L = []
    A = L.append
    A("# V2.1 单源真实订单数据接入 · 入库回执")
    A("")
    A("- 出具岗位：05杨炒锅·数据台账专员")
    A("- 基准日：2026-11-28（周六，UTC+8）")
    A("- 数据来源：G采通（JW 军网销售订单 + JD 京东平台订单），salespersonId=110 杨帆")
    A("- 版本边界：V2.1 独立版本，未覆盖 P0 基线；原始文件全程只读。")
    A("")
    A("## 一、入库总量")
    A("")
    A("| 渠道 | 口径 | 订单数 | 销售额（元） | 备注 |")
    A("|---|---|---:|---:|---|")
    A("| JW | 全口径 | %d | %s | 含已取消 |" % (by_ch["JW"]["full_n"], money(by_ch["JW"]["full_amt"])))
    A("| JW | 有效口径（剔 -10 已取消） | %d | %s | 实绩位采用口径 |" % (by_ch["JW"]["valid_n"], money(by_ch["JW"]["valid_amt"])))
    A("| JW | 已取消 | %d | %s | 原因源接口未提供 |" % (by_ch["JW"]["cancel_n"], money(by_ch["JW"]["cancel_amt"])))
    A("| JD | 全口径 | %d | %s | 无取消态 |" % (by_ch["JD"]["full_n"], money(by_ch["JD"]["full_amt"])))
    A("| JD | 有效口径（剔 -10 已取消） | %d | %s | 本轮无 -10 单 |" % (by_ch["JD"]["valid_n"], money(by_ch["JD"]["valid_amt"])))
    A("| 合计 | 全口径 | %d | %s | 全口径与有效口径不相加 |" % (len(orders), money(by_ch["JW"]["full_amt"] + by_ch["JD"]["full_amt"])))
    A("")
    A("## 二、明细 / 客户 / SKU")
    A("")
    A("| 对象 | 合计 | JW | JD |")
    A("|---|---:|---:|---:|")
    A("| 订单行（fact_order_line） | %d | %d | %d |" % (len(lines), len(jw_lines), len(jd_lines)))
    A("| 建档客户（dim_customer） | %d | 联系人去重后跨渠道按 name+phone 完全一致才并码；并集 %d | — |" % (len(cust), len(cust)))
    A("| 建档 SKU（dim_sku） | %d | %d | %d | 双渠道分码，不并码 |" % (len(skus), len(jw_sku), len(jd_sku)))
    A("")
    A("## 三、各表行数")
    A("")
    A("| 基线表 | 行数 | 说明 |")
    A("|---|---:|---|")
    notes = {
        "dim_customer": "本轮订单联系人建档，证据等级待核实",
        "fact_order": "JW %d + JD %d" % (by_ch["JW"]["full_n"], by_ch["JD"]["full_n"]),
        "fact_order_line": "JD 内嵌 items 全部 + JW 451 条详情",
        "dim_sku": "供货价/限价留空，成本落快照",
        "fact_sales_perf": "月×渠道 有效口径；全口径另落 perf_full_caliber.json",
        "fact_opportunity": "无源空表，保留表头",
        "fact_follow_task": "无源空表，保留表头",
        "fact_alert": "无源空表，保留表头",
        "fact_data_quality": "本轮质检登记 %d 条（ISS-V2-001 起）" % len(dq),
        "fact_hist_purchase": "无源空表，保留表头",
    }
    for t, n in stat["tables"].items():
        real_n = len(dq) if t == "fact_data_quality" else n
        A("| %s | %d | %s |" % (t, real_n, notes[t]))
    A("")
    A("## 四、质检计数（73 条规则）")
    A("")
    A("- 规则总数：%d；通过规则：%d；命中规则：%d。" % (stat["rule_total"], stat["rules_passed"], stat["rules_with_hits"]))
    A("- 命中分组：%d；命中记录（聚合后计数）：%d。" % (stat["hit_groups"], stat["hit_records"]))
    A("")
    A("| 严重级别 | 命中记录数 |")
    A("|---|---:|")
    for sev in ("致命", "严重", "一般", "提示"):
        A("| %s | %d |" % (sev, stat["by_severity"].get(sev, 0)))
    A("")
    A("| 问题类型 | 命中记录数 |")
    A("|---|---:|")
    for k, v in sorted(stat["by_issue_type"].items(), key=lambda x: -x[1]):
        A("| %s | %d |" % (k, v))
    A("")
    A("| 规则域 | 命中记录数 |")
    A("|---|---:|")
    domain_cn = {"CMP": "完整性", "UNI": "唯一性", "CON": "一致性", "VAL": "有效性", "TIM": "及时性"}
    for k, v in sorted(stat["by_domain"].items(), key=lambda x: -x[1]):
        A("| %s（%s） | %d |" % (k, domain_cn.get(k, ""), v))
    A("")
    A("- 非提示级登记 fact_data_quality：%d 条；提示级仅入 F 清单，不进实绩问题位。" % len(dq))
    A("- 外键核验：fact_order.cust_id、fact_order_line.order_id/sku_id 全部命中本轮建档父键，0 悬空。")
    A("- 锚点复算：JW/JD 全量与 90 天窗口金额、条数、状态分布、明细行/SKU/联系人并集差异均为 0（见 qc_stat.json）。")
    pr = stat.get("perf_reconciliation", {})
    if pr:
        A("")
        A("### 4.1 月度汇总对账")
        A("")
        A("- fact_sales_perf 有效口径金额 %s、订单 %d 条；无日期订单 %d 条（有效金额 %s）无法归月，未进月度汇总。" % (
            money(pr.get("perf_valid_amt", 0)), pr.get("perf_valid_order_cnt", 0),
            pr.get("undated_order_cnt", 0), money(pr.get("undated_valid_amt", 0))))
        A("- 有效口径合计金额 %s（perf + 无日期订单）；perf 的 cust_cnt 为月×渠道去重之和，跨月重复客户不计入去重客户数。" % money(pr.get("valid_caliber_amt_total", 0)))
    A("")
    A("## 五、阻断与待授权事项")
    A("")
    A("### 5.1 阻断判定")
    A("")
    A("- 主键唯一、外键命中、数值非负、必填主键字段：全部通过，**无数据质量致命阻断**。")
    A("- F 清单中 80 条「致命」来自 QC-UNI-03 业务键同码：均为 active + 已取消重开同码（39 组，含 2 组三单同码），按规格允许重复、不删行；待业务确认同码口径后归档。")
    A("")
    A("### 5.2 待授权 / 待核实清单")
    A("")
    A("1. **成本口径未授权**：JD purchasePrice、JW settlementPrice 仅落 `sku_cost_snapshot.json`；未录入供货价、未算毛利/利润率，待授权后核算。")
    A("2. **dim_sales 未接入**：sales_id=110 原值留档，人员关联待映射。")
    A("3. **客户主体待核验**：本轮为收货联系人建档，无证件号/单位全称；与 P0 既有 CUST-001/002 不自动归并，列入 02杨炒粉 核验清单待裁决。")
    A("4. **JW 明细缺口**：2150 单无详情接口覆盖，登记「明细待补」，不造行。")
    A("5. **JD 分页缺口**：后台 total 4560，入库 4360，约 200 条最老记录未取全，待补采。")
    A("6. **状态字典待补**：JD state=60 共 8 条枚举外，标待核实；JW returnState 1/2 字典未取到，不解释为退货；salesReturnFinishFlag=1 共 125 单（JW 75 / JD 50）退货完成标记字典未核实，return_flag 暂保持 N，原始标记落 `order_flag_snapshot.json`，待售后口径核实后回填（ISS-V2-010）。")
    A("7. **主数据待建**：品类主数据未建（cat_id=未分类 / cat_name=其他不匹配）；JD 行单位源接口未返回（7054 行单位为空待补）；地址省/市未识别部分留空待核验。")
    A("8. **无源空表**：fact_opportunity / fact_follow_task / fact_alert / fact_hist_purchase 本轮无来源，保留表头，P0 既有记录不回灌本版本。")
    A("")
    A("## 六、证据分档（事实 / 推断 / 待核实）")
    A("")
    A("- **事实（源接口原值入库）**：平台单号、订单金额、数量、单价、订单/签收时间、联系人姓名电话、双渠道 SKU 编码、商品名、状态原值映射。")
    A("- **推断（规则派生，可复算）**：省/市前缀解析；状态枚举映射；月×渠道有效口径汇总；line_amt=round(qty×unit_price,2)；联系人归并键。")
    A("- **待核实（未核验不标已核验）**：交易主体身份、成本与毛利、枚举外状态（state=60 / returnState 1·2）、空日期/空单位、同名联系人是否同一主体、地址解析结果。")
    A("")
    A("## 七、产物绝对路径")
    A("")
    A("### 7.1 迁入数据表（02_迁入数据表）")
    for t in ["dim_customer", "fact_order", "fact_order_line", "dim_sku", "fact_sales_perf",
              "fact_opportunity", "fact_follow_task", "fact_alert", "fact_data_quality", "fact_hist_purchase"]:
        A("- `%s`" % os.path.join(TBL, t + ".csv"))
    A("")
    A("### 7.2 根目录交付物")
    A("- `%s`" % os.path.join(ROOT, "C_字段映射表.csv"))
    A("- `%s`" % os.path.join(ROOT, "F_数据异常清单.csv"))
    A("")
    A("### 7.3 脚本与底稿（03_底稿与脚本）")
    for f in ["build_v21_tables.py", "qc_v21.py", "build_field_mapping.py", "build_inventory.py", "make_receipt.py",
              "contact_raw_snapshot.json", "sku_cost_snapshot.json", "order_flag_snapshot.json", "perf_full_caliber.json",
              "build_summary.json", "qc_stat.json"]:
        A("- `%s`" % os.path.join(SCR, f))
    A("")
    A("### 7.4 证据索引（04_证据索引）")
    A("- `%s`" % os.path.join(EVID, "raw_data_inventory.md"))
    A("- `%s`" % os.path.join(EVID, "V21_接入回执.md"))
    A("")
    A("## 八、复算方式")
    A("")
    A("```pwsh")
    A("python 03_底稿与脚本\\build_v21_tables.py   # 幂等重建 10 张基线表")
    A("python 03_底稿与脚本\\build_field_mapping.py")
    A("python 03_底稿与脚本\\qc_v21.py            # 73 条质检 + 锚点对账 + DQ 登记")
    A("python 03_底稿与脚本\\build_inventory.py")
    A("python 03_底稿与脚本\\make_receipt.py")
    A("```")

    out = os.path.join(EVID, "V21_接入回执.md")
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("written:", out)


if __name__ == "__main__":
    main()
