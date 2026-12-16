# -*- coding: utf-8 -*-
import json, os
OUT_DIR = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/04'
d = json.load(open(os.path.join(OUT_DIR,'staging_delivery.json'), encoding='utf-8'))
recs = json.load(open(os.path.join(OUT_DIR,'_records_all.json'), encoding='utf-8'))

def m(x): return f"{x:,.2f}"
def pct(x): return f"{x*100:.1f}%"

R = []
R.append("# 04杨炒蛋 · 12月在途订单交付风险清单（2026-12-14）\n")
R.append("> 责任岗：04杨炒蛋·订单交付队员。本清单仅做内部交付风险研判，不对外报价、不承诺交期、不主动联系客户承诺供货；对外动作须先经专项审批。\n")

# ① 口径与对账
rc = d['reconcile_vs_backend']; it = d['in_transit']
R.append("## ① 口径与对账\n")
R.append("- **取数口径**：`v37_orders` 中 `period='2026-12'` 且 `status NOT IN ('完成','已取消')` 计为未完成/在途；`v37_orders` 才带 `status/status_code`，`orders` 表 2221 行为无状态汇总，不参与在途判定。")
R.append(f"- **取数时点**：{d['as_of']}；距今未完成天数 =（{d['as_of']} − order_date）自然日。")
R.append("- **金额口径**：单额取自 `amount`；台账汇总与 `backend_monthly` 对账，不使用全表行金额重复计数。\n")
R.append("| 对账项 | 台账在途 | backend_monthly 合计 | 差额 |")
R.append("|---|---:|---:|---:|")
R.append(f"| 单数 | {it['cnt']} | {rc['backend_cnt']} | {rc['diff']['cnt']} |")
R.append(f"| 金额(元) | {m(it['amt'])} | {m(rc['backend_amt'])} | {m(rc['diff']['amt'])} |")
R.append("")
R.append(f"- 对账结论：**{'一致' if rc['match'] else '不一致'}**。同批次完成 {rc['backend_finished']['cnt']} 单 / {m(rc['backend_finished']['amt'])} 元；取消 {rc['backend_canceled']['cnt']} 单 / {m(rc['backend_canceled']['amt'])} 元；12月全量 188 单 / 1,125,425.14 元。\n")

# ② 风险规则
R.append("## ② 风险规则（先定规则，再逐单打分）\n")
R.append("| 规则 | 判定条件 | 分值 |")
R.append("|---|---|---:|")
R.append("| R1 超期 | 下单距今 >10 天；7–10 天记临近超期 | +3 / +1 |")
R.append("| R2 大额 | 单额 >2 万元；1–2 万元记中额 | +3 / +1 |")
R.append("| R3 资质/授权 | 友商品牌（得力/晨光）或单额≥1万，且 sku_checks 全部待核验、未授权报价承诺 | +2 |")
R.append("| R4 状态/归属异常 | 状态码非正常残留 / 批次备注异常 / 订单编码日期与 order_date 不符 | +3 |")
R.append("| R5 渠道风险 | 军网(JW)且在途≥7天；京东(JD)且单额>2万 | +1 |")
R.append("")
R.append("- **分级**：总分 ≥5 为**高**；2–4 为**中**；≤1 为**低**。")
R.append("- **Top10 排序权重**：金额 ×（1 + 在途天数/7），兼顾金额与逾期时长。\n")

# ③ Top10
R.append("## ③ Top10 风险单（金额×逾期加权）\n")
R.append("| 排名 | 订单号 | 客户 | 渠道 | 金额(元) | 在途天数 | 风险 | 命中规则 | 建议动作 | 责任岗 | 截止 |")
R.append("|---:|---|---|---|---:|---:|:---:|---|---|---|---|")
for i,x in enumerate(d['top10'],1):
    R.append(f"| {i} | {x['order_code']} | {x['customer']} | {x['source']} | {m(x['amount'])} | {x['days']} | {x['risk']} | {'、'.join(x['hit_rules'])} | {x['action']} | {x['owner']} | {x['due']} |")
R.append("")

# ④ 高/中风险滚动表
R.append("## ④ 高 / 中风险滚动表\n")
R.append(f"### 高风险（{len(d['high'])} 单）\n")
R.append("| 订单号 | 客户 | 渠道 | 金额(元) | 在途天数 | 命中规则 | 建议动作 | 责任岗 | 截止 |")
R.append("|---|---|---|---:|---:|---|---|---|---|")
for x in d['high']:
    R.append(f"| {x['order_code']} | {x['customer']} | {x['source']} | {m(x['amount'])} | {x['days']} | {'、'.join(x['hit_rules'])} | {x['action']} | {x['owner']} | {x['due']} |")
R.append("")
R.append(f"### 中风险（{len(d['mid'])} 单）\n")
R.append("| 订单号 | 客户 | 渠道 | 金额(元) | 在途天数 | 命中规则 | 建议动作 | 责任岗 | 截止 |")
R.append("|---|---|---|---:|---:|---|---|---|---|")
for x in d['mid']:
    R.append(f"| {x['order_code']} | {x['customer']} | {x['source']} | {m(x['amount'])} | {x['days']} | {'、'.join(x['hit_rules'])} | {x['action']} | {x['owner']} | {x['due']} |")
R.append("")

# 全量92
R.append("### 附录：12月在途全量 92 单逐单清单（按金额降序）\n")
R.append("| 订单号 | 客户 | 渠道 | 下单日期 | 金额(元) | 品类 | 状态 | 在途天数 | 风险 |")
R.append("|---|---|---|---|---:|---|---|---:|:---:|")
for x in sorted(recs, key=lambda z: z['amount'], reverse=True):
    R.append(f"| {x['order_code']} | {x['customer']} | {x['source']} | {x['order_date']} | {m(x['amount'])} | {x['category']} | {x['status']} | {x['days']} | {x['risk']} |")
R.append("")

# ⑤ 授权资质
at = d['auth_table']
R.append("## ⑤ 授权与资质\n")
R.append(f"**现状说明**：{at['note']}\n")
R.append("### 5.1 sku_checks（9 条）\n")
R.append("| 编号 | 品类 | SKU | 准入 | 供货来源 | 资质 | 授权状态 | 状态 |")
R.append("|---|---|---|---|---|---|---|---|")
for s in at['sku_checks']:
    R.append(f"| {s['check_id']} | {s['category']} | {s['sku']} | {s['admission']} | {s['supply_source']} | {s['qualification']} | {s['auth_status']} | {s['status']} |")
R.append("")
R.append("### 5.2 approvals（9 条审批待办/审核）\n")
R.append("| 审批号 | 对象 | 动作 | 状态 | 审批人 |")
R.append("|---|---|---|---|---|")
for a in at['approvals']:
    obj = a['obj'] if len(a['obj'])<=60 else a['obj'][:59]+'…'
    R.append(f"| {a['apr_id']} | {obj} | {a['action']} | {a['status']} | {a['approver']} |")
R.append("")
R.append("**缺口与风险**：① 库内无独立品牌授权台账表，也无授权到期日字段，授权到期/缺失无法逐品牌核出；② 9 条 sku_checks 均为“待核验/未授权报价承诺”，无 SKU 明细、库存、供应商、价格、资质落地证据；③ P-03（SKU/准入/库存/价格/资质核验）权限尚未开通、无开通回执，核验通过前不形成报价或供货承诺。\n")

# ⑥ 渠道品类集中度
R.append("## ⑥ 渠道 / 品类集中度\n")
R.append("### 分渠道\n")
R.append("| 渠道 | 在途单数 | 单数占比 | 在途金额(元) | 金额占比 |")
R.append("|---|---:|---:|---:|---:|")
for z in d['by_channel']:
    R.append(f"| {z['source']} | {z['cnt']} | {pct(z['cnt_share'])} | {m(z['amt'])} | {pct(z['amt_share'])} |")
R.append("")
R.append("### 分品类（按 proj 归类）\n")
R.append("| 品类 | 在途单数 | 单数占比 | 在途金额(元) | 金额占比 |")
R.append("|---|---:|---:|---:|---:|")
for z in d['by_category']:
    R.append(f"| {z['category']} | {z['cnt']} | {pct(z['cnt_share'])} | {m(z['amt'])} | {pct(z['amt_share'])} |")
R.append("")
top_ch = d['by_channel'][0]; top_cat = d['by_category'][0]
R.append(f"**集中度结论**：渠道上 {top_ch['source']} 占在途金额 {pct(top_ch['amt_share'])}，渠道集中；品类上 {top_cat['category']} 占 {pct(top_cat['amt_share'])}，叠加户外用品占 {pct(d['by_category'][1]['amt_share'])}，前两类合计约 {pct(d['by_category'][0]['amt_share']+d['by_category'][1]['amt_share'])}，需重点盯履约与供货稳定性。\n")

# ⑦ 下一步与责任人
R.append("## ⑦ 下一步与责任人\n")
R.append(f"- **高风险 {len(d['high'])} 单**：04杨炒蛋于 2026-12-15 前逐单催供应商、跟履约进度；命中 R3 的由 03杨炒饼 协同补授权/资质核验；命中 R4 的由 05杨炒锅 复核规格与归属。")
R.append(f"- **中风险 {len(d['mid'])} 单**：04杨炒蛋于 2026-12-16 前跟单观察，临近超期或金额上升时升级。")
R.append(f"- **低风险 {d['low_count']} 单**：04杨炒蛋于 2026-12-17 前常规跟单。")
R.append("- **边界约束**：本轮不对外联系供应商/客户、不报价、不承诺交期与供货；报价/投标/承诺另走 P-05 专项审批。\n")

# ⑧ 发布卡
R.append("## 发布卡\n")
R.append("title: 12月在途92单交付风险清单")
R.append(f"result: 截至2026-12-14在途{it['cnt']}单/{m(it['amt'])}元，与后台对账差额0；高风险{len(d['high'])}单、中风险{len(d['mid'])}单、低风险{d['low_count']}单；京东渠道占在途金额{pct(d['by_channel'][0]['amt_share'])}，授权台账未建表、9条sku待核验。")
R.append("status: 已完成")
R.append("evidence:")
R.append("  - SELECT COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' AND status NOT IN ('完成','已取消');")
R.append("  - SELECT intransit_cnt, intransit_amt, finished_cnt, finished_amt, canceled_cnt, canceled_amt FROM backend_monthly WHERE period='2026-12' AND source='合计';")
R.append("  - SELECT source, COUNT(*), ROUND(SUM(amount),2) FROM v37_orders WHERE period='2026-12' AND status='进行中' GROUP BY source;")
R.append("  - SELECT check_id, category, auth_status, status FROM sku_checks;")
R.append("  - SELECT apr_id, obj, status, approver FROM approvals;")

with open(os.path.join(OUT_DIR,'04_交付风险_20261214.md'),'w',encoding='utf-8') as f:
    f.write('\n'.join(R)+'\n')

print("md written:", os.path.join(OUT_DIR,'04_交付风险_20261214.md'))
print("高/中/低:", len(d['high']), len(d['mid']), d['low_count'])
