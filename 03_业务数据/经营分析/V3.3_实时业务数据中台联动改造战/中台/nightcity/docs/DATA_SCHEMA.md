# 数据契约

页面只吃两份 JSON，字段名必须一致。接真实数据 = 按下表生成这两个文件，再 `python3 build.py`。

## data/snapshot.json（中台快照，页面里叫 `D`）
| 字段 | 类型 | 说明 |
|---|---|---|
| meta.data_version | str | 顶部 LINK 标签 |
| gen | str | `YYYY-MM-DD HH:MM:SS`，顶部 SNAPSHOT 标签 |
| kpi | obj | valid_amt(元) valid_cnt cust_cnt aov repurchase_cust approval_pending check_pending alert_open |
| monthly | [{period:"2026-04",amt,cnt,cust_cnt,aov}] | 只放有数据的月份，金额单位元 |
| v37m | 同上(amt,cnt) | 另一口径的月度，"业绩视图"用 |
| channel / category | [{name,amt,cnt}] | 渠道、产品线 |
| tier | [{name:"A",value}] | 客户分层计数 |
| concentration | {named,total_amt,top5_pct} | v37 去重整单口径：先按 order_code 去重再按客户名聚合。named=去重后有名客户数；total_amt=去重全量金额（含未署名 E1，不并入客户）；top5_pct=前5有名客户金额 / 去重全量金额（%）。仅作客户集中度参考，与 backend 口径并列不相加。
| cust | [{n,t,a,o,p,r, city,ind,kw,ev,vs, m,rp,ld,ctg, mp,t1,t2,rl2,cb,st,ec, rt}] | 名称、分层A-D、金额(**万元**)、订单数、省份、风险文案；扩展字段：city 城市、ind 行业、kw 关键词、ev 证据等级、vs 核验状态、m 活跃月数、rp 复购笔数、ld 最近成交、ctg 品类数、mp 主营品类文本、t1/t2 一级/二级top品类、rl2 复购品类、cb 交叉品类、st 结构类型、ec 拓展候选、rt 风险标签。扩展字段均为台账/画像口径，主体未核验前须标注「待核」，无来源留空。 |
| fy_geo | {客户名:{p,basis}} | FY 成交客户地域兜底映射：p=省份；basis=`台账档案`（复用已核验）或`名称地名推断·待核验`。仅当台账档案无省份时兜底；收货地址分散不作归属依据；未署名/内部主体/经办名不映射。推断结果不落业务库，待 P-02 主体核验。 |
| feed | [{n,b,p,bg,dl,c,t}] | 标讯：项目名、采购单位、省份、预算(元)、剩余天数、品类、时间。**不要放联系人/电话** |
| inq_n / inq_prov / inq_cat | int / [[省,数]] / [{name,value}] | 标讯总数、省份TOP10、品类 |
| match | [{name:"M1",value}] | 标讯匹配等级 |
| match_reason | [{inq,level,status,geo,cat,hist,reason,note,src,at}] | 匹配可解释明细：标讯/等级/状态/地域·品类·历史采购三维度/理由/备注/来源/时间。本批全 M0（19 不匹配、1 阻断）；隔离测试 tender_matches 不计真实经营。 |
| opp | [{name:"线索",value}] | 商机池阶段计数 |
| opp_list | [{id,cust,demand,budget,risk,owner,next,src,date,verify,approval}] | 商机线索明细：需求/预算/风险/负责人/下一步/来源/日期/核验状态/审批状态。无证据链接 URL 不造数；线索均待验证、未进入审批流程。 |
| roles | {岗位名:{状态:数}} | 状态取 已完成/进行中/待启动/阻断-待授权 |
| agent_activity | {岗位名:{logs:[{task,at,type}]}} | 各岗审计工作记录：按任务去重、保留最近时间，最多 8 条；仅真实操作留痕，非在线心跳，无记录岗位不伪造。 |
| alerts | [{id,t,d,src,scope,method,o,s,rul,at}] | 待核告警：id 编号、t 类型、d 描述、src 来源、scope 影响范围、method 处置方法、o 负责人、s 状态、rul 处置口径、at 发现时间。无显式等级与影响金额字段，不补造。 |
| approvals | [{id,obj,act,s,apr,period,receipt,src}] | 人工审批事项：id 编号、obj 对象、act 动作、s 状态、apr 审批人、period 前置条件、receipt 回执、src 来源。外部动作均须人工授权。 |
| log | [{id,tb,ch,t}] | 台账变更日志 |
| jd / jw | {cnt,amt} | 京东慧采 / 军网汇总 |
| v37cats | {品类:订单数} | 商品大类 |
| cat_stats | [{l1,l2,amt,order_cnt,cust_cnt,repeat_cust_cnt,amt_share,order_share,cust_coverage,completeness,caliber,biz,conf}] | 品类体系明细：金额/笔数/客户数/复购客户/金额·笔数·客户覆盖率/方向映射/映射置信度。金额为正向订单金额（不含红冲冲抵），非利润；仅品类粒度，无 SKU/品牌/价格/库存/供货周期/供应商来源。 |
| cat_dict | [{l1,l2,biz,basis,conf,note}] | 品类→业务方向映射字典：依据、置信度、备注。置信度多为低，未核实前不作为供货承诺。 |
| cat_month | [{period,l1,l2,amt,order_cnt}] | 分品类月度金额与笔数（仅覆盖有记录月份）。 |

## data/fy.json（财年交易明细，页面里叫 `FY`）
顶层：fiscalYear, sourceCutoff, positive, negative, net, negativeRows, customerCount（金额单位元）。
`months` 固定 12 项，4 月起到次年 3 月，每项：
- key("2026-04") label("4月") status — `data` 有明细 / `empty` 覆盖区间内无记录 / `uncovered` 文件未覆盖
- positive customerCount negRows negative
- products: [{label,value}]
- customers: [{n,v,rows,first,last,pr:[[产品,金额]]}]  (v=该客户当月正向金额)

**铁律**：`empty`/`uncovered` 月份永远不填 0、不造客户；红冲（负数）单独统计；客户名要能和 snapshot.cust[].n 对上，省份才能上地图。
