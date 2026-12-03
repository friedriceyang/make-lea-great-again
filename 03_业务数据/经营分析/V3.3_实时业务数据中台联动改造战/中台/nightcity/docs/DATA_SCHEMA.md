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
| cust | [{n,t,a,o,p,r}] | 名称、分层A-D、金额(**万元**)、订单数、省份(未知写"未知")、风险文案(含"高/中/低") |
| feed | [{n,b,p,bg,dl,c,t}] | 标讯：项目名、采购单位、省份、预算(元)、剩余天数、品类、时间。**不要放联系人/电话** |
| inq_n / inq_prov / inq_cat | int / [[省,数]] / [{name,value}] | 标讯总数、省份TOP10、品类 |
| match | [{name:"M1",value}] | 标讯匹配等级 |
| opp | [{name:"线索",value}] | 商机池 |
| roles | {岗位名:{状态:数}} | 状态取 已完成/进行中/待启动/阻断-待授权 |
| alerts | [{id,t,o,s}] | 待核告警 |
| log | [{id,tb,ch,t}] | 台账变更日志 |
| jd / jw | {cnt,amt} | 京东慧采 / 军网汇总 |
| v37cats | {品类:订单数} | 商品大类 |

## data/fy.json（财年交易明细，页面里叫 `FY`）
顶层：fiscalYear, sourceCutoff, positive, negative, net, negativeRows, customerCount（金额单位元）。
`months` 固定 12 项，4 月起到次年 3 月，每项：
- key("2026-04") label("4月") status — `data` 有明细 / `empty` 覆盖区间内无记录 / `uncovered` 文件未覆盖
- positive customerCount negRows negative
- products: [{label,value}]
- customers: [{n,v,rows,first,last,pr:[[产品,金额]]}]  (v=该客户当月正向金额)

**铁律**：`empty`/`uncovered` 月份永远不填 0、不造客户；红冲（负数）单独统计；客户名要能和 snapshot.cust[].n 对上，省份才能上地图。
