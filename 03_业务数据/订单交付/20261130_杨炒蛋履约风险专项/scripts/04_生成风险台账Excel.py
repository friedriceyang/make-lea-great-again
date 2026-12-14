# -*- coding: utf-8 -*-
import pandas as pd, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战\02_迁入数据表"
OUT = r"D:\makeleagreatagain\03_业务数据\订单交付\20261130_杨炒蛋履约风险专项"
TODAY = pd.Timestamp("2026-11-28")

o = pd.read_csv(os.path.join(BASE,"fact_order.csv"), encoding="utf-8-sig", dtype=str)
cu = pd.read_csv(os.path.join(BASE,"dim_customer.csv"), encoding="utf-8-sig", dtype=str)
o["amt"]=pd.to_numeric(o.order_amt,errors="coerce").fillna(0)
o["order_dt"]=pd.to_datetime(o.order_date,errors="coerce")
o["age"]=(TODAY-o.order_dt).dt.days
o["sign_dt"]=pd.to_datetime(o.sign_date,errors="coerce")
o["cycle"]=(o.sign_dt-o.order_dt).dt.days
o=o.merge(cu[["cust_id","cust_name","province"]],on="cust_id",how="left")
prio={"已签收":0,"在途":1,"待发货":2,"待核实":3,"已取消":4}
o["prio"]=o.deliver_status.map(prio).fillna(9)
ded=o.sort_values(["prio","amt"],ascending=[True,False]).drop_duplicates(["platform_channel","order_no_platform"],keep="first")

w=pd.read_csv(os.path.join(OUT,"核验底稿","当前需盯办订单清单.csv"), encoding="utf-8-sig")
distinct=w.drop_duplicates("订单号")
print("盯办去重订单", len(distinct), round(distinct["金额"].sum(),2))

# ---------- 总量指标 ----------
it=ded[ded.deliver_status=="在途"]
ok=ded[(ded.deliver_status=="已签收")&ded.cycle.notna()&(ded.cycle>=0)]
metrics=[
 ("数据快照日","2026-11-28（G采通订单快照，evidence_level 全部为「待核实」）"),
 ("原始订单数",f"{len(o)} 单"),
 ("原始订单金额",f"{o.amt.sum():,.2f} 元"),
 ("去重后订单数（同平台同单号保留1单）",f"{len(ded)} 单"),
 ("去重后订单金额",f"{ded.amt.sum():,.2f} 元"),
 ("镜像/重复单",f"{len(o)-len(ded)} 单 / {(o.amt.sum()-ded.amt.sum()):,.2f} 元"),
 ("已签收",f"{(ded.deliver_status=='已签收').sum()} 单 / {ded[ded.deliver_status=='已签收'].amt.sum():,.2f} 元"),
 ("在途",f"{len(it)} 单 / {it.amt.sum():,.2f} 元"),
 ("已取消（去重后）",f"{(ded.deliver_status=='已取消').sum()} 单 / {ded[ded.deliver_status=='已取消'].amt.sum():,.2f} 元"),
 ("待发货 / 待核实",f"{(ded.deliver_status=='待发货').sum()} 单 / {(ded.deliver_status=='待核实').sum()} 单"),
 ("在途 >30 天",f"{(it.age>30).sum()} 单 / {it[it.age>30].amt.sum():,.2f} 元"),
 ("在途 >90 天",f"{(it.age>90).sum()} 单 / {it[it.age>90].amt.sum():,.2f} 元"),
 ("在途 >365 天",f"{(it.age>365).sum()} 单 / {it[it.age>365].amt.sum():,.2f} 元"),
 ("签收周期中位数（JD / JW）",f"{ok[ok.platform_channel=='JD'].cycle.median():.0f} 天 / {ok[ok.platform_channel=='JW'].cycle.median():.0f} 天"),
 ("签收周期 P95（JD / JW）",f"{ok[ok.platform_channel=='JD'].cycle.quantile(.95):.0f} 天 / {ok[ok.platform_channel=='JW'].cycle.quantile(.95):.0f} 天"),
 ("签收 >30 天",f"{(ok.cycle>30).sum()} 单 / {ok[ok.cycle>30].amt.sum():,.2f} 元"),
 ("军网无商品明细订单",f"2150 单 / 24,575,590.20 元（占原始金额 53.7%）"),
 ("重复单号组",f"39 组 / 80 单 / {3445278.93:,.2f} 元"),
 ("承诺交期字段（promise_days）完整率","0.0%（100% 空）"),
 ("回款账期字段完整率","0.0%（ar_due_date / ar_paid_date 全空）"),
 ("取消原因 / 退货标识","取消原因 100% 空；退货标识 100% 为 N"),
 ("当前需盯办（去重）",f"{len(distinct)} 单 / {distinct['金额'].sum():,.2f} 元"),
]

# ---------- 风险台账 ----------
risks=[
 ("R01","数据与流程","合同/订单未登记承诺交期，无法计算准时交付率与逾期率，履约KPI不可度量","阻断","全量 6961 单","6961 单 / 45,724,450.97 元","fact_order.promise_days 100% 为空","在 G采通订单主表补「承诺交期」字段；历史订单按客户要求到货日回溯补录；未约定交期的按平台规则设默认时效（JD 次日/隔日，JW 3 日历日）","04杨炒蛋 + 05杨炒锅（字段与口径）","12-05 前出字段方案，12-12 前完成近 90 天订单补录","待启动","连续 2 周补录率 <80% 即上报杨炒饭"),
 ("R02","规格不符","军网订单无商品明细，无法做 SKU/规格/数量/单价逐项核对，存在错发、少发、验收不符风险","阻断","JW 2150 单","2150 单 / 24,575,590.20 元（占 53.7%）","fact_order_line 仅有 4811 单明细，JW 仅 451 单有明细","向 G采通申请订单明细导出权限；无权限的按单号回查原单截图留档；大额单（≥5万）逐单人工补录明细","04杨炒蛋 + 业务员（sales_id 110）","12-02 前提交权限申请，12-10 前完成 ≥5 万订单明细补录","待启动","权限申请 5 个工作日无答复即升级"),
 ("R03","延迟","僵尸在途：超 90 天仍在途 17 单、82.97 万元；超 365 天 15 单、77.76 万元，最长 738 天，已形成「已下单未闭环」敞口","阻断","17 单（>90天）","829,726.34 元","deliver_status=在途 且 age>90；头部 ORD-JW-238653（47.11万，423天）、ORD-JW-211668（22.59万，606天）","逐单三查：承运轨迹、仓储出库单、客户签收/验收单；能补发的补发，不能交付的走退款/关单；每单出书面结论","04杨炒蛋（主办）+ 仓储 + 业务员","12-05 前完成 17 单核查结论，12-12 前完成关单或补发","待启动","单笔 ≥10 万且 3 个工作日无结论即升级至杨炒饭"),
 ("R04","流程","重复单号 39 组 80 单 344.53 万元，其中 41 单 171.67 万元为镜像单，导致取消率虚高、存在重复发货与重复开票风险","影响","39 组 / 80 单","3,445,278.93 元（占 7.5%）","同 platform_channel + order_no_platform 出现多单，状态多为「已取消/已签收」","建立单号唯一性校验；39 组逐组确认唯一有效单；镜像单标注作废不参与业绩与履约统计；核对是否已重复发货/开票","04杨炒蛋 + 05杨炒锅","12-06 前完成 39 组判定并回写","待启动","出现同单号重复发货即升级"),
 ("R05","延迟","签收周期长尾：超 30 天签收 73 单、350.66 万元；JW 最长 213 天，P99 30.6 天","影响","73 单","3,506,612.64 元","sign_date - order_date > 30 天","对 73 单逐单确认是「真实慢交付」还是「签收日期后补录」；真实慢交付纳入承运商考核；补录问题修正流程","04杨炒蛋","12-10 前完成归因分类","待启动","同一承运商连续 3 单 >30 天即约谈"),
 ("R06","售后","取消原因 100% 为空、退货标识 100% 为 N，交付失败与售后不可归因，无法识别系统性质量问题","影响","全量","127 单取消（去重后 86 单）/ 1,827,951.29 元","cancel_reason 全空；return_flag 全 N","取消单必须填原因码（客户取消/缺货/价格/规格不符/重复单/超时）；售后单独立台账，标注 SKU 与责任方","04杨炒蛋 + 客服","12-08 前上线原因码，12-15 前补录近 90 天取消单","待启动","原因码缺失率 >20% 上报"),
 ("R07","流程","回款账期字段全空，交付完成与回款脱节，赊销敞口不可见","影响","全量","45,724,450.97 元","ar_due_date / ar_paid_date 100% 为空","交付签收即触发应收登记（签收日 + 账期）；财务与订单系统对接账期字段","财务 + 04杨炒蛋","12-12 前确认账期规则，12-20 前完成字段对接","待启动","单客户应收 >50 万且逾期即升级"),
 ("R08","延迟","待发货超 7 天 1 单（21 天，570 元）；历史「待核实」8 单滞留 789-924 天（1.80 万元），状态未清零","提示","9 单","18,530.00 元","deliver_status=待发货/待核实 且 age 超阈值","待发货单 24 小时内确认库存出库；8 单历史待核实逐单判定「已完结/关单/补录」","04杨炒蛋 + 仓储","12-02 前清零","待启动","—"),
 ("R09","延迟","偏远地区交付：近 90 天 62 单、44.85 万元（海南 8 单 17.81 万、内蒙古在途 2 单 10.96 万、西藏/青海/新疆/宁夏/甘肃均有单），承运受限与时效不可控","提示","62 单","448,523.11 元","province ∈ 新疆/西藏/青海/宁夏/内蒙古/海南/甘肃 且 age≤90","下单前确认承运商是否接单与到达时效；偏远单在订单备注标注「时效不承诺」；优先选择可到达的承运方式","04杨炒蛋 + 业务员","即日起执行，12-05 前出偏远承运商清单","待启动","客户投诉时效即升级"),
 ("R10","规格不符","大额工程/安装类商品（光端机 47.16 万、电缆警示桩 40.64 万、拼接屏 21.31 万、防爆门 19.32 万、暖气片 19.25 万、靶场系统 33.6 万等），验收环节复杂，签收≠验收合格","提示","TOP20 SKU","约 380 万元（TOP20 SKU 行金额合计口径）","fact_order_line 金额 TOP20 SKU 清单","此类订单交付前确认安装/调试责任方与验收标准；签收单注明「外观验收，功能验收另计」；留存开箱与调试记录","04杨炒蛋 + 供应商","按单执行，12-08 前补全在途大额单验收条款","待启动","验收争议即升级"),
 ("R11","价格/金额","单笔 137.02 万元、80.96 万元异常大额订单，疑为合同汇总或跨单合并，履约对象与交付批次不明确","提示","2 单","2,179,645.00 元","ORD-JW-241921、ORD-JW-296275","核实是否为单笔订单；如为合同汇总，拆分为可交付批次并挂接明细","04杨炒蛋 + 业务员","12-05 前核实","待启动","确认合同汇总即要求拆单"),
 ("R12","数据质量","客户主数据不完整（客户名为「1」「93069部队」「王老师」等），收货单位、收货人、地址与联系方式无法从主数据直接确认","提示","主数据","—","dim_customer.cust_name 存在非规范值","交付前逐单核对收货信息（原始订单含地址与联系人）；回写规范客户名称与统一社会信用代码","05杨炒锅 + 04杨炒蛋","12-15 前完成大额客户规范化","待启动","—"),
]
df_r=pd.DataFrame(risks,columns=["风险ID","类别","风险描述","等级","涉及对象","规模","依据","处置动作","责任人","时限","状态","升级条件"])

# ---------- 写 Excel ----------
wb=Workbook(); 
hdr_fill=PatternFill("solid",fgColor="1F3864"); hdr_font=Font(color="FFFFFF",bold=True,size=10)
thin=Side(style="thin",color="BFBFBF"); border=Border(left=thin,right=thin,top=thin,bottom=thin)
lvl_fill={"阻断":PatternFill("solid",fgColor="FFC7CE"),"影响":PatternFill("solid",fgColor="FFEB9C"),"提示":PatternFill("solid",fgColor="DDEBF7")}

def style(ws, widths, freeze="A2", level_col=None):
    for i,wd in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=wd
    for c in ws[1]:
        c.fill=hdr_fill; c.font=hdr_font; c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); c.border=border
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.border=border; c.alignment=Alignment(vertical="top",wrap_text=True); c.font=Font(size=10)
        if level_col:
            v=row[level_col].value
            if v in lvl_fill: row[level_col].fill=lvl_fill[v]
    ws.freeze_panes=freeze
    ws.auto_filter.ref=ws.dimensions

ws=wb.active; ws.title="01_履约总览"
ws.append(["指标","数值"])
for k,v in metrics: ws.append([k,v])
style(ws,[38,72])

ws=wb.create_sheet("02_风险台账")
ws.append(list(df_r.columns))
for _,r in df_r.iterrows(): ws.append(list(r.values))
style(ws,[8,12,52,7,20,26,34,44,20,30,9,26],level_col=3)

ws=wb.create_sheet("03_需盯办清单")
cols=["风险类别","订单号","平台","平台单号","客户","省份","下单日","账龄(天)","金额","状态","处置说明"]
ws.append(cols)
agg=(w.groupby("订单号").agg({"风险类别":lambda s:"/".join(sorted(set(s))),"平台":"first","平台单号":"first",
      "客户":"first","省份":"first","下单日":"first","账龄(天)":"first","金额":"first","状态":"first",
      "处置说明":lambda s:"；".join(sorted(set(s)))}).reset_index())
for _,r in agg.sort_values("金额",ascending=False).iterrows(): ws.append([r[c] for c in cols])
style(ws,[18,18,7,24,16,8,12,9,13,9,40])

for name,path,wid in [("04_重复单号39组","核验底稿\\重复单号39组明细.csv",[7,26,6,13,16,14,12]),
                      ("05_超30天签收","核验底稿\\签收超30天清单.csv",[18,22,7,16,16,8,12,9,13,9,12,8]),
                      ("06_取消订单原始清单","核验底稿\\已取消订单全量清单.csv",[18,22,7,16,16,8,12,13,9])]:
    d=pd.read_csv(os.path.join(OUT,path),encoding="utf-8-sig")
    ws=wb.create_sheet(name); ws.append(list(d.columns))
    for _,r in d.iterrows(): ws.append(list(r.values))
    style(ws,wid)

fp=os.path.join(OUT,"杨炒蛋_订单交付履约风险台账_20261130.xlsx")
wb.save(fp)
print("SAVED",fp)
