# V2.1 原始数据证据索引（raw_data_inventory）

- 基准日：2026-11-28（周六，UTC+8）
- 只读声明：本目录原始文件全程只读，未做任何修改；下表行数/字节由脚本实时复算。
- 口径基线：`03_底稿与脚本/build_spec.md`。

## 一、文件清单总览

| 文件名 | 字节大小 | 来源接口 | 采集时间 | 覆盖期间 | 行数/记录数 | 字段数 | 入库口径 |
|---|---:|---|---|---|---:|---:|---|
| jw_orders_raw.json | 2809222 | G采通 `/apinew/manage/order/pageList`（salespersonId=110 杨帆） | 2026-11-28 08:19:25 | 2024-03-26 16:48:50 ~ 2026-11-27 15:12:03 | 2601 | 34 | JW 军网销售订单全量，入库 fact_order
| jd_orders_raw.jsonl | 24438659 | G采通 `/api/manage/order/queryJdpOrderData`（salesPersonId=110） | 2026-11-28 08:20:39 | 2024-04-13 11:29:44 ~ 2026-11-27 17:17:13 | 原始 6160 行；按主键 id 去重后 4360 条 | 110 | JD 京东平台订单，入库 fact_order/fact_order_line
| jd_orders_raw.json | 5197043 | 同 JD 接口，早期分页拉取残留 | 2026-11-28 08:20:39 | 早期分页区间 | 1100 行 | 110 | **不入库**，仅作版本留痕，不重复建档
| jw_90d_ids.json | 3608 | JW 90 天窗口主键清单（派生自订单列表） | 2026-11-28 | 窗口 2026-08-30 ~ 2026-11-28（本地） | 451 个主键 | 1（整型数组） | 仅用于锚点复算对账，不入库
| jw_details.jsonl | 999001 | G采通 `/apinew/manage/order/detail`（451 条详情） | 2026-11-28 | 对应窗口订单 | 451 条详情；2297 行商品明细 | 顶层 6；明细行 11 | JW 仅这 451 单有商品行，入库 fact_order_line

## 二、范围限制与已知缺口

1. **JD 分页缺口**：后台 total 4560，本轮去重入库 4360 条；约 200 条最老记录分页未取全，已登记缺口，不补造记录。
2. **JW 明细覆盖**：仅 451 条窗口订单拉到详情商品行；其余 2150 单无明细接口覆盖，fact_order_line 不造行，登记「明细待补」。
3. **时间口径**：JW orderTime 为本地时间；JD orderTime 为 UTC ISO，入库已转东八区 +8。
4. **空值与异常**：JW 1 条 orderTime 为空（ORD-JW-180601）；JD state=60 共 8 条为 2024 年老单，枚举外取值，标待核实不臆造。
5. **状态字典**：JW returnState 1/2 字典未取到，标【待核实】，禁止解释为退货；salesReturnFlag 为本轮退货标记来源；salesReturnFinishFlag=1 共 125 单（JW 75 / JD 50）退货完成标记字典未核实，原始值落 `03_底稿与脚本/order_flag_snapshot.json`，return_flag 暂保持 N，待售后口径核实后回填。
6. **成本口径**：JD purchasePrice 为采购价、JW settlementPrice 为扣服务费后结算价；未授权核实前不录入供货价、不算毛利，原始值落 `03_底稿与脚本/sku_cost_snapshot.json`。
7. **联系人层级**：JW name/phone、JD jdReciverName/mobile 为收货联系人，非成交主体；无证件号/单位全称字段。

## 三、源字段清单

### 3.1 jw_orders_raw.json（订单头，34 字段）

```
address, applyId, autoAllocation, deliveryState, deliveryTime, deliveryType, id, leiPhone, logistics, logisticsCompany, logisticsCompanyCode, logisticsNo, logisticsState, memo, name, orderPrice, orderTime, payBackState, phone, projectId, projectName, returnState, salesReturnFinishFlag, salesReturnFlag, salesReturnState, salesperson, salespersonId, servicePrice, sourceType, state, targetOrderCode, targetPlatformId, targetPlatformName, tlwOrderId
```

### 3.2 jd_orders_raw.jsonl（订单头，110 字段）

```
aiUploadSignRemark, aiUploadSignTime, allowDirectShipment, applyId, biddingReportFlag, buyerMemo, cancelTime, consumerType, contactMobile, contractCode, contractType, contractUploadTime, contractUrl, createTime, deadlineTime, deliveryNoteList, deliveryReceiptUploadTime, deliveryTime, detailAddress, electronicContractUrl, email, entrustId, entrustRemark, factoryDeliveryFlag, freight, id, incomeLogisticsCompany, incomeLogisticsCompanyCode, incomeLogisticsData, incomeLogisticsNo, incomeUploadtime, incomeUrl, incomingTicketState, invoiceList, invoiceListUrls, isAiUploadSign, isCheckAndAccept, itemCount, jdBuyerName, jdExtInfo, jdOrderId, jdOrderIdList, jdPtradeOrderItems, jdReciverName, latestDeliveryTime, logisticsCompany, logisticsCompanyCode, logisticsNo, mobile, needSignCertificate, orderDistributionTime, orderFinishTime, orderId, orderPrice, orderTime, outStockAddress, outStockTime, overDeadline, payChannel, payState, payTime, payType, payablePrice, paymentPrice, paymentTime, paymentType, platformId, projectId, projectName, purchaseContractUploadtime, purchaseContractUrl, purchasePrice, realServiceProviderName, receiptPicUploadTime, receiptUploadTime, receiptUrlList, relationFilingIds, rpaResult, rpaStatus, salesPersonId, salesPersonName, salesReturnFinishFlag, salesReturnFlag, selfSupplyFlag, serverCompanyName, serverMemo, serverName, serverShopId, serverUserId, serviceCharge, serviceRatio, settleState, settleType, shopId, shopName, showUnderLineTml, siCollectionAmount, siConfirmation, siConfirmationDate, signCertificateStatus, signDeadline, signDeadlineSource, signReceiptUploadTime, signRejectReason, state, totalDiscount, updateTime, updateTimeEnd, updateTimeStart, userPin
```

### 3.3 jw_details.jsonl 顶层字段 / 明细行字段

顶层：
```
allocationInfo, consignee, items, order, order_id, stateList
```
明细行 items[]：
```
attrs, entrustId, entrustNo, model, name, num, price, propertiesName, skuId, targetSkuId, unit
```

## 四、锚点复核（入库后复算，0 差异）

| 口径 | 指标 | 锚点值 | 入库复算 | 差异 |
|---|---|---:|---:|---:|
| JW 全量 | 订单数 | 2601 | 2601 | 0 |
| JW 全量 | 全口径金额 | 27,694,787.27 | 27,694,787.27 | 0.00 |
| JW 全量 | 取消单 / 非取消金额 | 127 / 24,150,149.72 | 127 / 24,150,149.72 | 0 / 0.00 |
| JW 90 天窗口 | 订单数 / 全口径金额 | 451 / 3,119,197.07 | 451 / 3,119,197.07 | 0 / 0.00 |
| JW 窗口 | state 50/20/-10 | 357 / 73 / 21 | 357 / 73 / 21 | 0 |
| JW 窗口 | 取消金额 / 非取消单量 / 非取消金额 | 408,097.53 / 430 / 2,711,099.54 | 408,097.53 / 430 / 2,711,099.54 | 0.00 / 0 / 0.00 |
| JW 窗口 | returnState 0/1/2 | 268 / 2 / 181 | 268 / 2 / 181 | 0 |
| JD 全量 | 订单数 / 全口径金额 | 4360 / 18,029,663.70 | 4360 / 18,029,663.70 | 0 / 0.00 |
| JD 全量 | 明细行 / SKU 数 | 5407 / 4260 | 5407 / 4260 | 0 |
| JD 窗口 | 订单数 / 全口径金额 | 525 / 3,307,347.58 | 525 / 3,307,347.58 | 0 / 0.00 |
| JD 窗口 | state 50/40/20/30 | 409 / 104 / 6 / 6 | 409 / 104 / 6 / 6 | 0 |
| JD 窗口 | 明细行 / SKU 数 | 983 / 806 | 983 / 806 | 0 |
| 联系人 | JW / JD / 并集 | 869 / 3950 / 4819 | 869 / 3950 / 4819 | 0 |
| JW 详情 | 详情单 / 明细行 / SKU | 451 / 2297 / 641 | 451 / 2297 / 641 | 0 |
