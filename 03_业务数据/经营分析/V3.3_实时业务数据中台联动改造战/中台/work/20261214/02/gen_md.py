# -*- coding: utf-8 -*-
import json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = r"D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/work/20261214/02"
with open(os.path.join(BASE,"staging_customers.json"),encoding="utf-8") as f:
    data = json.load(f)
with open(os.path.join(BASE,"_raw.json"),encoding="utf-8") as f:
    raw = {r["cust_id"]: r for r in json.load(f)}

def w(ln=""):
    out.append(ln)

out = []
w("# 02杨炒粉 · A层10户客户深度画像（20261214）")
w("")
w("- 研究岗位：02杨炒粉·客户研究队员；参考日期：2026-12-14；数据源：中台 ops.db（只读）")
w("- 覆盖范围：customers 表中 A 层 research_status 为「未研究/待建档」（含 1 户「内部准备中」）共 10 户")
w("- 口径说明：")
w("  - 成交节奏/客单价/月均单数取自 orders 表（与 customers.orders、amt_wan 一致的完整集合）；SKU、纸种、纸品占比、渠道取自 v37_orders（去重订单号；渠道金额为行级汇总）。")
w("  - 复购间隔中位数：v37_orders 中按订单号去重后取 distinct order_date 升序，相邻日期差（天）取中位数（偶数个取中间两值平均）；无 v37 明细的户记「未知」。")
w("  - 沉默天数 = 2026-12-14 − 最后下单日期；>90 天计为沉默超线。")
w("  - tender_matches 表 108 条均指向 tenders 表 3 条【隔离测试】公告（is_test=1），不作为本户真实中标/匹配证据；tenders 表无真实数据。")
w("  - 库内没有的字段一律记「未知」，不以相近客户数据顶替；需求假设中标注「待验证假设」的未经客户确认，不认定为真实需求。")
w("")

# 汇总表
w("## 一、汇总表")
w("")
w("| 序号 | cust_id | 客户名称 | 金额(万) | 单数 | 最后下单 | 沉默天数 | 研究结论 |")
w("|---|---|---|---|---|---|---|---|")
for i, x in enumerate(data, 1):
    w(f"| {i} | {x['cust_id']} | {x['name']} | {x['amt_wan']} | {x['orders_n']} | {x['last_date']} | {x['silent_days']} | {x['research_conclusion']} |")
w("")

# 逐户
w("## 二、逐户画像")
for i, x in enumerate(data, 1):
    cid = x["cust_id"]; r = raw[cid]
    w("")
    w(f"### {i}. {cid} {x['name']}")
    w("")
    w(f"- 分层：{x['tier']} ｜ 历史采购：{x['amt_wan']} 万 / {x['orders_n']} 单 ｜ 最后下单：{x['last_date']} ｜ 沉默：{x['silent_days']} 天{'（>90天，沉默超线）' if x['silent_days'] and x['silent_days']>90 else '（未超90天）'} ｜ 证据等级：{x['evidence_level']} ｜ 库内状态：{r['research_status']}")
    # 1 成交节奏
    w("")
    w("**1）成交节奏（近 12 个月按月单数 / 金额，orders 表实测）**")
    w("")
    w("| 月份 | 单数 | 金额(元) |")
    w("|---|---|---|")
    for m in x["monthly"]:
        w(f"| {m['m']} | {m['cnt']} | {m['amt']} |")
    w("")
    w("```sql")
    w(f"SELECT period AS m, COUNT(*) AS cnt, ROUND(SUM(amt),2) AS amt")
    w(f"FROM orders WHERE cust_id = '{cid}' AND period >= '2025-12'")
    w(f"GROUP BY period ORDER BY period;")
    w("```")
    # 2 客单价与复购
    w("")
    w("**2）客单价与复购**")
    w("")
    w(f"- 平均单额：{x['avg_amt']} 元（orders 合计金额 ÷ 单数）")
    w(f"- 月均单数：{r['monthly_avg_orders']} 单（orders 单数 ÷ 有成交月份数 {len(r['months_present'])}）")
    if x["median_gap_days"] is not None:
        w(f"- 相邻下单间隔中位数：{x['median_gap_days']} 天（算法：v37_orders 按订单号去重，distinct order_date 升序后相邻日期差取中位数，偶数个取中间两值平均；样本间隔数 {r['v37']['gap_n']}）")
    else:
        w("- 相邻下单间隔中位数：未知（该户无 v37 SKU 级订单行，仅有月份粒度，无法计算精确间隔）")
    w(f"- 最近下单距今天数：{x['silent_days']} 天；{'沉默 >90 天' if x['silent_days'] and x['silent_days']>90 else '未超 90 天'}")
    w("")
    w("```sql")
    w(f"-- 间隔中位数（有 v37 明细时）")
    w(f"SELECT order_date FROM v37_orders WHERE cust_id = '{cid}' GROUP BY order_date ORDER BY order_date;")
    w("```")
    # 3 品类结构
    w("")
    w("**3）品类结构**")
    w("")
    if x["paper_ratio"] is not None:
        pr = x["paper_ratio"]
        w(f"- 纸品占比：{pr*100:.2f}%（v37_orders 行级，paper_flag=1 行数 ÷ 总行数）")
        if x["paper_kinds"]:
            w("- 纸种分布：" + "；".join(f"{k['kind']} {k['n']} 行" for k in x["paper_kinds"]))
        else:
            w("- 纸种分布：无纸品成交记录")
        w("- Top5 SKU（按成交行数）：")
        for s in x["top_skus"]:
            w(f"  - {s['sku']}（{s['n']} 行）")
        w("- 渠道结构（channel_cat，行级 / 行级金额）：")
        for c in x["channels"]:
            w(f"  - {c['channel']}：{c['rows']} 行 / {c['amt']} 元")
    else:
        w("- 纸品占比：未知（v37 无 SKU 级订单行）")
        w("- 纸种分布：未知")
        w("- Top5 SKU：未知")
        w("- 渠道结构：未知（v37 无 SKU 级订单行）；orders 表一级品类如下")
    w("- orders 一级品类（历史采购构成）：" + "；".join(f"{l['product_l1']} {l['n']}单/{l['amt']}元" for l in r["orders_l1"]))
    w("")
    w("```sql")
    w(f"SELECT paper_flag, COUNT(*) AS n FROM v37_orders WHERE cust_id='{cid}' GROUP BY paper_flag;")
    w(f"SELECT paper_kind, COUNT(*) AS n FROM v37_orders WHERE cust_id='{cid}' AND paper_flag=1 AND paper_kind<>'' GROUP BY paper_kind;")
    w(f"SELECT sku, COUNT(*) AS n FROM v37_orders WHERE cust_id='{cid}' GROUP BY sku ORDER BY n DESC, sku LIMIT 5;")
    w(f"SELECT channel_cat, COUNT(*) AS n, ROUND(SUM(amount),2) AS amt FROM v37_orders WHERE cust_id='{cid}' GROUP BY channel_cat ORDER BY amt DESC;")
    w("```")
    # 4 需求假设
    w("")
    w("**4）需求假设**")
    for h in x["demand_hypotheses"]:
        w(f"- 【{h['level']}｜依据：{h['basis']}】{h['text']}")
    # 5 切入产品
    w("")
    w("**5）可切入产品**")
    if x["entry_products"]:
        for e in x["entry_products"]:
            w(f"- {e['name']}：{e['why']}")
    else:
        w("- 暂不推荐产品：SKU 明细与采购用途缺失，需先外部补证。")
    # 6 结论
    w("")
    w(f"**6）研究状态结论：{x['research_conclusion']}**")
    w("")
    w(f"- 理由：{x['research_reason']}")
    # 7 缺失项
    w("")
    w("**7）缺失项**")
    for g in x["gaps"]:
        w(f"- {g}")
    w("")

# 发布卡
w("## 发布卡")
w("")
w("title: A层10户客户研究画像")
w("result: 10户A层待建档客户完成深度画像：可研究6户、信息不足1户、建议放弃3户；历史采购16.45万~120.17万、7~499单，沉默86~192天；其中2户已有复印纸成交（天章/乐活天章/信易安/得力/珊瑚海）。")
w("status: 已完成")
w("evidence:")
w("  - SELECT period, COUNT(*) cnt, ROUND(SUM(amt),2) amt FROM orders WHERE cust_id=? AND period>='2025-12' GROUP BY period ORDER BY period;")
w("  - SELECT order_date FROM v37_orders WHERE cust_id=? GROUP BY order_date ORDER BY order_date;  -- 相邻日差取中位数")
w("  - SELECT paper_flag, paper_kind, COUNT(*) n FROM v37_orders WHERE cust_id=? GROUP BY paper_flag, paper_kind;")
w("  - SELECT sku, COUNT(*) n FROM v37_orders WHERE cust_id=? GROUP BY sku ORDER BY n DESC, sku LIMIT 5;")
w("  - SELECT channel_cat, COUNT(*) n, ROUND(SUM(amount),2) amt FROM v37_orders WHERE cust_id=? GROUP BY channel_cat ORDER BY amt DESC;")

md = "\n".join(out) + "\n"
with open(os.path.join(BASE,"02_客户画像_20261214.md"),"w",encoding="utf-8") as f:
    f.write(md)
print("md written, chars=", len(md))
