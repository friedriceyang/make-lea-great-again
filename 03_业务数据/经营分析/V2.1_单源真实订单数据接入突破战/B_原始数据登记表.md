# B_原始数据登记表（V2.1 单源真实订单数据接入）

- 基准日：2026-11-28（周六，UTC+8）｜登记：05杨炒锅·数据台账专员｜复核：06杨炒勺
- 只读声明：`01_原始数据\` 五个文件全程只读，未做任何修改；行数/字节由脚本实时复算，明细见 `04_证据索引\raw_data_inventory.md`。
- 提供方：G采通后台 g3-manage.tlwok.com；采集账号 salespersonId=110（杨帆）；采集方式会话内只读查询，无写操作。

## 一、原始文件登记

| # | 文件名 | 字节 | 来源接口 | 采集时间 | 覆盖期间 | 行数/记录数 | 字段数 | 入库口径 |
|---|---|---:|---|---|---|---:|---:|---|
| 1 | jw_orders_raw.json | 2,809,222 | `/apinew/manage/order/pageList`（JW 军网销售订单） | 2026-11-28 08:19:25 | 2024-03-26 16:48:50 ~ 2026-11-27 15:12:03 | 2,601 | 34 | 入库 fact_order（JW） |
| 2 | jd_orders_raw.jsonl | 24,438,659 | `/api/manage/order/queryJdpOrderData`（JD 京东平台订单） | 2026-11-28 08:20:39 | 2024-04-13 11:29:44 ~ 2026-11-27 17:17:13 | 原始 6,160 行；按主键 id 去重后 4,360 | 110 | 入库 fact_order / fact_order_line（JD） |
| 3 | jd_orders_raw.json | 5,197,043 | 同 JD 接口，早期分页拉取残留 | 2026-11-28 08:20:39 | 早期分页区间 | 1,100 | 110 | **不入库**，仅版本留痕，不重复建档 |
| 4 | jw_90d_ids.json | 3,608 | JW 90 天窗口主键清单（派生自订单列表） | 2026-11-28 | 窗口 2026-08-30 ~ 2026-11-28（本地） | 451 个主键 | 1（整型数组） | 仅锚点对账，不入库 |
| 5 | jw_details.jsonl | 999,001 | `/apinew/manage/order/detail`（451 条详情） | 2026-11-28 | 对应窗口订单 | 451 条详情；2,297 行商品明细 | 顶层 6；明细行 11 | 入库 fact_order_line（JW 仅窗口 451 单） |

## 二、关键字段登记

### 2.1 JW 订单头（34 字段）

`address, applyId, autoAllocation, deliveryState, deliveryTime, deliveryType, id, leiPhone, logistics, logisticsCompany, logisticsCompanyCode, logisticsNo, memo, name, orderPrice, orderTime, payBackState, phone, projectId, projectName, returnState, salesReturnFinishFlag, salesReturnFlag, salesReturnState, salesperson, salespersonId, servicePrice, sourceType, state, targetOrderCode, targetPlatformId, targetPlatformName, tlwOrderId`

### 2.2 JD 订单头（110 字段，节选入库相关）

`id, jdOrderId, orderId, projectName, shopName, orderPrice, purchasePrice, totalDiscount, freight, paymentPrice, state, serverCompanyName, serverName, jdReciverName, detailAddress, mobile, orderTime, orderFinishTime, orderDistributionTime, deliveryTime, cancelTime, payState, payTime, payType, payChannel, settleState, settleType, salesPersonId, salesPersonName, salesReturnFlag, salesReturnFinishFlag, jdPtradeOrderItems[], userPin, consumerType, itemCount, serviceCharge, serviceRatio, siCollectionAmount`（全量字段清单见 raw_data_inventory.md §3.2）

### 2.3 JW 详情明细行（items[]）

`attrs, entrustId, entrustNo, model, name, num, price, propertiesName, skuId, targetSkuId, unit`；顶层另含 `allocationInfo`（settlementPrice 结算价、servicePrice 服务费、serviceRatio）、`consignee`、`stateList`。

## 三、范围限制与已知缺口（如实登记，不补造）

1. **JD 分页缺口**：后台 total 4,560，去重入库 4,360；约 200 条最老记录分页未取全；90 天窗口内未见缺口证据，长历史口径受限。
2. **JW 明细覆盖**：仅 451 条窗口订单拉到详情商品行；其余 2,150 单无明细接口覆盖，fact_order_line 不造行。
3. **时间口径**：JW orderTime 为本地时间；JD orderTime 为 UTC ISO，入库转东八区 +8。
4. **空值与异常**：JW 1 条 orderTime 为空（ORD-JW-180601，368,000.00 元）；JD state=60 共 8 条为 2024 年老单，枚举外取值，标待核实。
5. **状态字典**：JW returnState 1/2 字典未取到，标【待核实】，禁止解释为退货；salesReturnFinishFlag=1 共 125 单（JW 75 / JD 50）退货完成标记待核实。
6. **成本口径**：JD purchasePrice 为采购价、JW settlementPrice 为扣服务费后结算价；未授权核实前不录入供货价、不算毛利，原始值落 `03_底稿与脚本\sku_cost_snapshot.json`。
7. **联系人层级**：JW name/phone、JD jdReciverName/mobile 为收货联系人，非成交主体；无证件号/单位全称字段。
8. **数据源边界**：本轮仅 G采通（JW+JD 两来源）；京东销售后台、军网后台、BI、其他军网渠道未接入。

## 四、锚点复核记录（入库后复算，0 差异）

| 口径 | 指标 | 锚点值 | 入库复算 | 差异 |
|---|---|---:|---:|---:|
| JW 全量 | 订单数 / 金额 | 2,601 / 27,694,787.27 | 2,601 / 27,694,787.27 | 0 / 0.00 |
| JW 全量 | 取消单 / 非取消金额 | 127 / 24,150,149.72 | 127 / 24,150,149.72 | 0 / 0.00 |
| JW 90 天窗口 | 订单数 / 全口径金额 | 451 / 3,119,197.07 | 451 / 3,119,197.07 | 0 / 0.00 |
| JW 窗口 | state 50/20/-10 | 357 / 73 / 21 | 357 / 73 / 21 | 0 |
| JW 窗口 | 取消金额 / 非取消单量 / 非取消金额 | 408,097.53 / 430 / 2,711,099.54 | 408,097.53 / 430 / 2,711,099.54 | 0 / 0 / 0.00 |
| JW 窗口 | returnState 0/1/2 | 268 / 2 / 181 | 268 / 2 / 181 | 0 |
| JD 全量 | 订单数 / 全口径金额 | 4,360 / 18,029,663.70 | 4,360 / 18,029,663.70 | 0 / 0.00 |
| JD 全量 | 明细行 / SKU 数 | 5,407 / 4,260 | 5,407 / 4,260 | 0 |
| JD 窗口 | 订单数 / 全口径金额 | 525 / 3,307,347.58 | 525 / 3,307,347.58 | 0 / 0.00 |
| JD 窗口 | state 50/40/20/30 | 409 / 104 / 6 / 6 | 409 / 104 / 6 / 6 | 0 |
| JD 窗口 | 明细行 / SKU 数 | 983 / 806 | 983 / 806 | 0 |
| 联系人 | JW / JD / 并集 | 869 / 3,950 / 4,819 | 869 / 3,950 / 4,819 | 0 |
| JW 详情 | 详情单 / 明细行 / SKU | 451 / 2,297 / 641 | 451 / 2,297 / 641 | 0 |
