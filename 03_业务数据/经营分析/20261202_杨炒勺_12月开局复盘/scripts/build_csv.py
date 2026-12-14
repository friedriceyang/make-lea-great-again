# -*- coding: utf-8 -*-
"""由 baseline_recompute.json 生成 复盘拆解_20261202.csv 与 12月任务卡_20261202.csv。"""
import csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
r = json.load(open(os.path.join(BASE, "baseline_recompute.json"), encoding="utf-8"))

def wan(x): return round(x / 10000, 2)
rows = []
def add(dim, group, n, amt, share="", avg="", level="【事实】", note=""):
    amt_v = round(amt, 2) if isinstance(amt, (int, float)) else ""
    rows.append({"维度": dim, "分组": group, "单量": n, "金额(元)": amt_v,
                 "金额(万)": wan(amt) if isinstance(amt, (int, float)) else "",
                 "占比%": share, "笔均(元)": avg,
                 "证据等级": level, "口径/算法说明": note})

nov_amt = r["nov"]["amt"]; dec_amt = r["dec"]["amt"]

# 一、总量与时间窗
add("总量", "全量 2026-11-01~12-02", r["total"]["n"], r["total"]["amt"], "100.00",
    round(r["total"]["amt"]/r["total"]["n"], 2), note="CSV 全量 539 行求和；成交额口径")
add("总量", "11月全月（后台下单时间口径）", r["nov"]["n"], nov_amt, "100.00",
    r["nov_avg_order"], note="下单时间 2026-11-01~11-30；成交额，未剔除取消单")
add("总量", "12月开局 12-01~12-02", r["dec"]["n"], dec_amt, "100.00",
    round(dec_amt/r["dec"]["n"], 2), level="【事实】",
    note="12-02 为进行中口径·非终值；成交额")
add("总量", "12-01（终值）", r["dec_daily"]["2026-12-01"]["n"], r["dec_daily"]["2026-12-01"]["amt"],
    round(r["dec_daily"]["2026-12-01"]["amt"]/dec_amt*100, 2),
    round(r["dec_daily"]["2026-12-01"]["amt"]/r["dec_daily"]["2026-12-01"]["n"], 2))
add("总量", "12-02（进行中·非终值）", r["dec_daily"]["2026-12-02"]["n"], r["dec_daily"]["2026-12-02"]["amt"],
    round(r["dec_daily"]["2026-12-02"]["amt"]/dec_amt*100, 2),
    round(r["dec_daily"]["2026-12-02"]["amt"]/r["dec_daily"]["2026-12-02"]["n"], 2),
    level="【事实】", note="当日仍在进单，晚些时候会继续变化（进行中快照）")
add("对比基数", "11月同期 11-01~11-02", r["nov_early_1_2"]["n"], r["nov_early_1_2"]["amt"],
    round(r["nov_early_1_2"]["amt"]/nov_amt*100, 2),
    round(r["nov_early_1_2"]["amt"]/r["nov_early_1_2"]["n"], 2),
    note="用于开局节奏对比；基数极低，金额对比参考意义有限")

# 二、11月渠道
for k, v in r["nov_by_source"].items():
    add("11月渠道", k, v["n"], v["amt"], round(v["amt"]/nov_amt*100, 2), v["avg"])
# 三、11月状态
st = r["nov_by_status"]
done = r["nov_completed"]; canc = r["nov_cancelled"]; keep = r["nov_excl_cancelled"]
prog_n = r["nov"]["n"] - done["n"] - canc["n"]
prog_amt = nov_amt - done["amt"] - canc["amt"]
add("11月状态", "已完成（JW已完成+JD完成）", done["n"], done["amt"], round(done["amt"]/nov_amt*100, 2),
    round(done["amt"]/done["n"], 2))
add("11月状态", "进行中（待分配/已分配/等待出库/发货/收货）", prog_n, prog_amt,
    round(prog_amt/nov_amt*100, 2), round(prog_amt/prog_n, 2),
    note="状态未闭环，不计为已成交落袋")
add("11月状态", "已取消", canc["n"], canc["amt"], round(canc["amt"]/nov_amt*100, 2),
    round(canc["amt"]/canc["n"], 2))
add("11月状态", "剔除已取消后（保留口径）", keep["n"], keep["amt"], round(keep["amt"]/nov_amt*100, 2),
    round(keep["amt"]/keep["n"], 2), note="510 单 / 297.18 万")

# 四、11月客户 TOP10
for i, (k, v) in enumerate(list(r["nov_customers"].items())[:10], 1):
    note = "正常采购·计入业绩（用户2026-12-02裁定）；服务商账号字段分组；未做同主体归并" if k == "宁波臻庆信息技术有限公司" else "服务商账号字段分组；未做同主体归并"
    add("11月客户TOP10", f"{i}. {k}", v["n"], v["amt"], v["share"], v["avg"], note=note)
add("11月集中度", "CR1 / CR3 / CR5 / CR10", "", "", f"{r['nov_cr1']} / {r['nov_cr3']} / {r['nov_cr5']} / {r['nov_cr10']}",
    "", note="按未归并客户名计算；归并后集中度可能小幅上移")

# 五、11月项目 TOP10
for i, (k, v) in enumerate(list(r["nov_projects"].items())[:10], 1):
    add("11月项目TOP10", f"{i}. {k}", v["n"], v["amt"], v["share"],
        round(v["amt"]/v["n"], 2))
add("11月项目", "3C 相关项目合计（项目名含3C）", r["nov_3c"]["n"], r["nov_3c"]["amt"], r["nov_3c"]["share"],
    round(r["nov_3c"]["amt"]/r["nov_3c"]["n"], 2))

# 六、11月金额分布
add("11月金额分布", "单笔≥1万元", r["nov_orders_ge10k"]["n"], r["nov_orders_ge10k"]["amt"],
    round(r["nov_orders_ge10k"]["amt"]/nov_amt*100, 2),
    round(r["nov_orders_ge10k"]["amt"]/r["nov_orders_ge10k"]["n"], 2))
add("11月金额分布", "单笔<1000元", r["nov_orders_lt1k"]["n"], "",
    round(r["nov_orders_lt1k"]["n"]/r["nov"]["n"]*100, 2), "", note="按单量占比")

# 七、12月开局渠道/状态/服务商
for k, v in r["dec_by_source"].items():
    add("12月开局渠道", k, v["n"], v["amt"], round(v["amt"]/dec_amt*100, 2), v["avg"])
for k, v in r["dec_by_status"].items():
    add("12月开局状态", k, v["n"], v["amt"], round(v["amt"]/dec_amt*100, 2), v["avg"],
        level="【事实】")
for k, v in r["dec_customers"].items():
    add("12月开局服务商", k, v["n"], v["amt"], v["share"], v["avg"])
ty = 72535.18
add("12月开局大单", "TY202411-CG86-8（天章长春·企采-线下竞价·已分配）", 1, ty,
    round(ty/dec_amt*100, 2), ty, level="【事实】",
    note="占开局金额 47.90%；占 12-02 当日 66.55%；已分配状态，按履约节奏跟踪")
add("12月开局大单", "剔除 TY 大单后（19 单）", 19, round(dec_amt-ty, 2),
    round((dec_amt-ty)/dec_amt*100, 2), round((dec_amt-ty)/19, 2))

# 八、口径情景
add("口径情景", "保留口径（7 组同单号多行全保留）", r["nov"]["n"], nov_amt, "100.00",
    r["nov_avg_order"], level="【事实】", note="7 组同单号多行全量保留；成交额口径")
add("口径情景", "按订单编号强去重（每组留 1 行）", r["nov_dedup_orderid"]["n"],
    r["nov_dedup_orderid"]["amt"], round(r["nov_dedup_orderid"]["amt"]/nov_amt*100, 2),
    round(r["nov_dedup_orderid"]["amt"]/r["nov_dedup_orderid"]["n"], 2), level="【事实】（情景测算）",
    note="敏感性情景：按订单编号每组留 1 行；与保留口径差 7 单 / 11.73 万")
add("口径情景", "本地台账口径（业务日期，含EAS/妥了网）", 540, 3220900.00, "", "",
    level="【事实】（台账快照）", note="台账 540 笔 / 322.09 万；与后台 519 单 / 318.57 万并列留存")

with open(os.path.join(BASE, "复盘拆解_20261202.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["维度", "分组", "单量", "金额(元)", "金额(万)", "占比%", "笔均(元)", "证据等级", "口径/算法说明"])
    w.writeheader(); w.writerows(rows)

# ===== 任务卡 =====
tasks = [
 ["T-20261202-01", "宁波臻庆信息技术有限公司", "02杨炒粉/03杨炒饼",
  "臻庆已由用户 2026-12-02 认定为正常采购、计入业绩，按可持续收入口径处理；纳入 TOP 客户周度跟踪，维护复购节奏与对接状态",
  "CSV 实算：臻庆 9 单 660,832.00 元，占 11 月 20.74%；4 笔≥10 万为 198,400/122,868/122,868/112,960，合计 55.71 万【事实】；正常采购·计入业绩（用户 2026-12-02 裁定）",
  "P1", "杨帆（统筹）", "2026-12-05",
  "单一客户集中度建议日常跟踪，但不构成收入不可持续判断；对外承诺仍须授权"],
 ["T-20261202-02", "11月回流15户（上一轮桥接清单）", "02杨炒粉",
  "逐户标注存量回流订单近期需求与对接状态，形成待跟进清单；无记录项标‘跟进记录缺失’，不虚构客户反馈",
  "上一轮复盘：回流 15 户贡献 69.10 万、占增量 46.0%【内部历史数据】",
  "P1", "杨帆（统筹）", "2026-12-05",
  "缺商机/接触记录则转化率不可算；不据此预判复购成败"],
 ["T-20261202-03", "存量缩减与流失户（长沙舜辰/宿州畅栎/辽宁雪辰等）", "02杨炒粉",
  "对缩减/流失户列入沉默户观察清单，跟踪后续采购动向；不虚构客户反馈",
  "上一轮复盘：缩减 8 户 -60.66 万、流失 7 户 -9.02 万【内部历史数据】；不归因个人能力或行情",
  "P1", "杨帆（统筹）", "2026-12-05",
  "无跟进记录不下流失定论"],
 ["T-20261202-06", "12月开局前三家：天章长春/哈尔滨天章/哈市分公司经理", "02杨炒粉",
  "梳理三家 12 月订单品类与对接状态，形成开局客户跟进表；标注后续可承接品类与下一步动作",
  "CSV 实算：三家合计 138,465.73 元、占开局 91.42%（长春 53.70%/哈尔滨 23.22%/哈市 14.50%）【事实】",
  "P2", "杨帆（统筹）", "2026-12-05",
  "开局客户集中于三家，单家波动即影响月度节奏"],
 ["T-20261202-08", "12月新客线索补位", "01杨炒面",
  "基于历史品类缺口与区域（全国盘）输出 12 月目标新客线索清单，写明来源、区域、品类、切入点；潜在价值标注假设",
  "上一轮台账口径：11 月新客 0 户【内部历史数据】；本轮 CSV 仅含成交结果",
  "P2", "杨帆（统筹）", "2026-12-08",
  "无线索来源与转化率数据，价值以后续数据测算；不得编造客户"],
 ["T-20261202-09", "品类与渠道分散机会梳理", "03杨炒饼",
  "识别链路外可拓展品类与 G采通 外可布局渠道候选，输出依据/历史样本/假设/置信度清单",
  "上一轮复盘：链路占 84.6%、G采通委托占 93.4%【内部历史数据】；本轮后台口径渠道仅 JW/JD 两类【事实】",
  "P2", "杨帆（统筹）", "2026-12-10",
  "授权与供货未核前不对外铺开；不做无依据价值承诺"],
 ["T-20261202-11", "12月预测口径与数据条件检查", "06杨炒勺",
  "检查连续月份数据是否满足预测前提，写明方法、假设；低置信度预测不进考核",
  "技能模块10：预测需连续序列；当前仅 FY26 内片段窗口、12 月仅 2 天【限制】",
  "P3", "杨帆（统筹）", "2026-12-08",
  "数据补齐前只给区间与低置信度说明，不出单点预测值"],
]
with open(os.path.join(BASE, "12月任务卡_20261202.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["任务ID", "客户/商机", "责任岗", "目标动作", "依据证据", "优先级", "责任人", "截止日期", "风险"])
    w.writerows(tasks)

print("CSV 写出完成：", len(rows), "行拆解；", len(tasks), "条任务")
