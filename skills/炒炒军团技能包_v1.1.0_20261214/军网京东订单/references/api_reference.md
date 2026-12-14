# G采通后台接口与字段参考

> 所有接口均在已登录浏览器页面上下文调用（同源，自动带登录 cookie）。以下为 2026-11-26 实测结构，后台改版时以页面实际表头为准复核。

## 1. 业务员列表（姓名 → salespersonId）

- `GET /api/manage/common/data/salesperson/list`
- 响应 `result[]`：

| 字段 | 含义 |
|---|---|
| `id` | 业务员 ID，即订单接口的 `salespersonId` |
| `name` | 业务员姓名（页面下拉显示名） |
| `qwId` | 企业微信账号（可能为 null） |
| `mobile` | 手机号（可能为 null） |

匹配方式：按 `name` 精确匹配；注意 RDC 前缀、生僻字、首尾空格。

## 2. 销售订单分页列表（入口 A / 入口 B）

- `GET /apinew/manage/order/pageList?pageNum=<页码>&pageSize=200&salespersonId=<业务员ID>`
- 入口 B 按订单号直查：追加 `&targetOrderCode=<销售订单编号>`（实测该参数名命中，其余 orderCode/orderNo/orderNumber 等均不生效）。
- 响应：`result.total`（命中总数）、`result.list[]`。

`list[]` 关键字段：

| 字段 | 表格列 | 说明 |
|---|---|---|
| `id` | — | 订单主键，**查分配记录用这个** |
| `projectName` | 项目名称 | |
| `targetPlatformName` | 对接平台 | 可能为 null，展示填 `-` |
| `targetOrderCode` | 订单编号 | 展示用编号，勿与 `id` 混用 |
| `orderPrice` | 订单金额 | 字符串，如 `"1970.00"` |
| `salesperson` | 业务员 | 可能为 null（以筛选的 salespersonId 为准） |
| `orderTime` | 下单时间 | `YYYY-MM-DD HH:MM:SS`，日期取前 10 位 |
| `sourceType` | 订单类型 | 1=API订单，2=线下导入（参照值） |
| `name` | 收货人 | |
| `phone` | 联系方式 | |
| `address` | 收货地址 | |
| `memo` | 备注 | |
| `tlwOrderId` | 天章订单号 | |

分页：`pageSize` 实测支持 200；循环 `pageNum` 直到累计条数 ≥ `total`。

> 日期筛选：列表接口 URL 实测不接收可靠的日期 query 参数；前端日期控件输入也不一定绑定到请求。统一在本地按 `orderTime` 前缀过滤目标日期。

## 2b. JD 平台订单分页列表（京东订单，入口 A 合并来源之一）

- `POST /api/manage/order/queryJdpOrderData`，请求体 JSON：`{"salesPersonId":<业务员ID>,"pageNum":<页码>,"pageSize":200}`
- **业务员筛选参数名是 `salesPersonId`**（`salespersonId/salesPersonName/salespersonName` 均不生效）。分页参数是 `pageNum/pageSize`（与分配订单接口的 `pageIndex` 不同）。
- 响应 `result.total`、`result.jdPtradeOrders[]`。
- 字段映射：

| 字段 | 表格列 | 说明 |
|---|---|---|
| `jdOrderId` | 订单编号 | 京东订单号 |
| `projectName` | 项目名称 | |
| `shopName` | 对接平台/店铺 | 可能为空，展示填 `-` |
| `orderPrice` | 订单金额 | 数值 |
| `salesPersonName` | 业务员 | |
| `serverCompanyName` | 服务商账号 | 服务商公司名称 |
| `serverName` | 服务商用户名 | 可能为空 |
| `orderTime` | 下单时间 | **ISO 带 `+00:00`（UTC），需转北京时间 +8 后再取日期** |
| `jdReciverName` | 收货人 | |
| `mobile` | 联系方式 | |
| `detailAddress` | 收货地址 | |

- 日期在本地过滤：把 `orderTime` 转东八区后取 `YYYY-MM-DD` 与目标日期比较。
- 稳定性注意：`pageSize=200` 偶发某页 `result=null`（整页空）；遇到空页时，把该区间改用 `pageSize=100` 重拉补齐，不要直接跳过。
- 本接口记录自带服务商公司名，无需再逐单调分配记录。

## 3. 分配记录（服务商账号）

- `GET /apinew/manage/order/records?id=<订单主键 id>`
- 响应 `result[]`，一条订单可能多条（分配 / 取消）：

| 字段 | 含义 |
|---|---|
| `entrustNo` | 分配订单编码 |
| `createTime` | 创建时间 |
| `cancle` | 分配 / 取消 文案 |
| `cancleState` | 状态码（0 为有效分配，参照值） |
| `buyerName` | **服务商账号**（表格取这个） |
| `distributorUserName` | 全链客户账号（可能为空） |
| `serviceRatio` | 服务费率，如 `"2.0"` |
| `operator` | 操作员 |
| `projectName` | 项目名称 |
| `applyNumber` | 售后申请编号（可能为 null） |

取值口径：一单多条记录时，**按 `createTime` 倒序取时间最靠后的一条**，服务商账号取该条 `buyerName`；不按"有效分配"过滤。最新一条 `buyerName` 为空时填 `-`。

## 4. 分配订单分页列表（入口 C · 服务商历史订单）

- `GET /apinew/manage/entrust/purchase/assignOrder/pageList?pageIndex=<页码>&pageSize=200&serviceProviderName=<服务商名称>`
- **分页参数名是 `pageIndex`，不是 `pageNum`**（实测该接口 `pageNum/pageNo/page/current` 均不翻页，相邻页返回重复数据；`pageIndex` 相邻页 0 重复）。`pageSize` 实测 200 稳定；过大（如 500）时翻页会失效，不要用。
- 响应 `result.total`、`result.list[]`。服务商筛选参数名 `serviceProviderName`（`buyerName` / `serviceProviderId` / `serviceName` 等均不生效）。
- 字段映射：

| 字段 | 表格列 | 说明 |
|---|---|---|
| `serviceProviderName` | 服务商账号 | |
| `projectName` | 项目名称 | |
| `platformName` | 对接平台 | 可能为 null，展示填 `-` |
| `targetOrderCode` | 订单编号 | 销售订单编号 |
| `entrustNo` | 分配订单编码 | 分配视角编号，勿与 `targetOrderCode` 混用 |
| `orderPrice` | 订单金额 | 字符串 |
| `salespersonName` | 业务员 | |
| `originalCreateDate` | 下单时间 | `YYYY-MM-DD HH:MM:SS` |
| `entrustTime` | 分配时间 | |
| `consigneeName` | 收货人 | |
| `receiveMobile` | 联系方式 | |
| `receiveFullAddress` | 收货地址 | |

- 该接口日期参数不外露；需要限定时在本地按 `originalCreateDate` 前缀过滤目标日期。
- 本接口按分配订单编码直查用 `entrustNo=<分配订单编码>`；销售订单编号 `targetOrderCode` 不作为本接口筛选参数。
- 与销售订单列表的区别：本接口面向服务商分配视角，服务商字段为 `serviceProviderName`；销售订单记录里的服务商需经第 3 节分配记录取 `buyerName`。

## 5. 浏览器内调用示例（bu.js 同步 XHR）

```javascript
// 业务员列表
const x = new XMLHttpRequest();
x.open('GET', '/api/manage/common/data/salesperson/list', false);
x.send();
const sales = JSON.parse(x.responseText).result;
const me = sales.find(s => s.name === '本次任务指定的业务员姓名');

// 分页拉订单
const all = [];
let page = 1, total = 0;
while (true) {
  const x2 = new XMLHttpRequest();
  x2.open('GET', `/apinew/manage/order/pageList?pageNum=${page}&pageSize=200&salespersonId=${me.id}`, false);
  x2.send();
  const j = JSON.parse(x2.responseText);
  all.push(...j.result.list);
  total = j.result.total;
  if (all.length >= total) break;
  page++;
}
const target = '2026-11-26';
const today = all.filter(o => String(o.orderTime).startsWith(target));

// 单笔订单分配记录
const x3 = new XMLHttpRequest();
x3.open('GET', `/apinew/manage/order/records?id=${today[0].id}`, false);
x3.send();
const records = JSON.parse(x3.responseText).result;

// 入口 B：按销售订单编号直查
const x4 = new XMLHttpRequest();
x4.open('GET', '/apinew/manage/order/pageList?pageNum=1&pageSize=200&targetOrderCode=' + encodeURIComponent('202609110139-2'), false);
x4.send();
const byCode = JSON.parse(x4.responseText).result.list;

// 入口 C：按服务商名称拉全部历史分配订单（注意分页参数是 pageIndex）
const svcAll = [];
let sp = 1, stotal = 0;
while (true) {
  const x5 = new XMLHttpRequest();
  x5.open('GET', `/apinew/manage/entrust/purchase/assignOrder/pageList?pageIndex=${sp}&pageSize=200&serviceProviderName=` + encodeURIComponent('天章长春分公司'), false);
  x5.send();
  const j5 = JSON.parse(x5.responseText);
  svcAll.push(...j5.result.list);
  stotal = j5.result.total;
  if (svcAll.length >= stotal) break;
  sp++;
}

// JD 平台订单（京东）：POST，业务员 salesPersonId，分页 pageNum；orderTime 为 UTC，需转 +8
const jdAll = [];
let jp = 1, jtotal = 0;
while (true) {
  const x6 = new XMLHttpRequest();
  x6.open('POST', '/api/manage/order/queryJdpOrderData', false);
  x6.setRequestHeader('Content-Type', 'application/json');
  x6.send(JSON.stringify({ salesPersonId: me.id, pageNum: jp, pageSize: 200 }));
  const j6 = JSON.parse(x6.responseText);
  const list = (j6.result && j6.result.jdPtradeOrders) || [];
  jdAll.push(...list);
  jtotal = j6.result.total || 0;
  if (jdAll.length >= jtotal || list.length === 0) break;
  jp++;
}
```

## 6. 样例（字段示例，姓名 / 订单 / 金额均以后台实际返回为准）

订单：

```json
{
  "id": 327365,
  "projectName": "企采-线下投标",
  "targetPlatformName": null,
  "targetOrderCode": "202609110139-2",
  "orderTime": "2026-11-26 10:02:45",
  "orderPrice": "1970.00",
  "salesperson": "业务员姓名",
  "sourceType": 2
}
```

分配记录：

```json
[{
  "entrustNo": "202609110139-2001",
  "createTime": "2026-11-26 10:53:07",
  "cancle": "分配",
  "cancleState": 0,
  "buyerName": "天章长春分公司",
  "distributorUserName": "",
  "serviceRatio": "2.0",
  "operator": "黄伯豪",
  "projectName": "企采-线下投标"
}]
```
