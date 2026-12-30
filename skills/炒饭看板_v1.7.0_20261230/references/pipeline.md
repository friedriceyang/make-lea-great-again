# 中台流水线契约与排障

## 目录与文件契约

| 路径 | 角色 | 读写 |
|---|---|---|
| `data/ops.db` | 唯一可信源，SQLite 单文件 | 业务脚本只读；各岗写入经 `lib/store.py` |
| `data/snapshot.json` | 快照导出，供页面读取 | 只读展示导出，不回写业务表 |
| `data/data.js` | legacy 兼容（`window.SNAPSHOT = ...`） | 导出物，`.gitignore` 排除 |
| `data/inquiry_collect_YYYYMMDD.json` | 01 标讯台账 | 只读 JSON，按前缀自动取最新 |
| `data/cust_inq_match_YYYYMMDD.json` | 客户×标讯匹配台账 | 只读 JSON，按前缀自动取最新 |
| `data/customer_strategy_20261203.json` | 策略兜底台账 | 固定兜底，缺失时给空串 |
| `data/customer_roster_20261203.json` | 客户底册兜底台账 | 固定兜底 |
| `nightcity/src/template.html` | 页面模板，占位符 `__D__/__FY__/__MAP__` | 构建时替换 |
| `nightcity/data/snapshot.json`、`fy.json` | 夜城页面契约 | 构建产物 |
| `nightcity/dist/index.html` | 单文件看板产物 | 构建产物，再复制为根 `index.html` |
| `reports/晨间扫描_YYYYMMDD.md/.html` | 晨间扫描归档 | 只读 md 渲染 html |
| `reports/商机更新_YYYYMMDD.md` | 商机更新日志 | 归档 |

## 数据流（五段）

```
① 数据入口
  A 岗位写库：Store.upsert_*(d, role, task, basis) → 同步写 audit_log
  B 只读台账 JSON：inquiry_collect_* / cust_inq_match_*（不入库）
  C 业务明细聚合：v37_orders / backend_monthly（只读计算）
        │
② 唯一可信源 ops.db
  业务表 + audit_log（role · task · changed_at · basis）
        │  export_snapshot.py → Store.export_snapshot()
③ 快照导出 data/snapshot.json + data/data.js
  全表读取；当月业绩行改由 v37_orders 按 order_code 去重实时聚合（src: v37_live）
        │  build_nightcity.py
④ 构建注入
  快照 → 夜城契约 nightcity/data/{snapshot,fy}.json
  替换模板占位符 → nightcity/dist/index.html
  复制为根 index.html → serve.prepress 重打 .gz
        │  verify_nightcity.py
⑤ 四道闸验收 → serve.py :8899（旧夜之城，内部验收）→ 浏览器实读文本回台账核对 → sync_dashboard.ps1 -Force → 销售指挥台 V9.1 :8900（对外看板，dashboard_link.py 退出码 0）
```

## 口径定义（并列，不相加）

- **v37 去重整单口径**：`v37_orders` 按 `order_code` 去重，整单金额；商品行级再算品类笔数与纸品行。
- **orders 交易明细口径**：历史 `orders` 表，金额累加；净额=正向+红冲，红冲不单独上图。
- **backend 后台实取口径**：`backend_monthly` 批次表；当月行由 v37 实时覆盖，历史月沿用批次值；补齐行、合计类行不进渠道拆分。
- 三套口径同页并列展示，**不相加、不相减**；未覆盖月份不填 0、不造客户。
- 当月柱、晶体月线、V3.7 月度必须同一来源，页面上两个 12 月数字应一致。

## 快照导出的主要表

`customers`、`orders`、`opportunities`、`action_cards`、`sku_checks`、`agent_tasks`、`alerts`、`approvals`、`audit_log`（末 200 条）、`category_dict`、`product_stats`、`category_month`、`customer_structure`、`customer_profile`、`tenders`、`tender_matches`、`opportunity_products`、`match_rule_versions`、`action_pool`、`v37_cust_profile`、`v37_inquiry`、`v37_match`；另聚合 `v37_summary`、`backend`、`fy_monthly`、`fy_month_customers`、`dash`。

## 岗位归属与状态归一

- **归属字段**：商机 `owner_role`、告警 `owner`、审批 `approver`；看板上的岗位归属是库字段，不是文案。
- **联岗归并**：`role.split("/")[0]`，联岗任务只记主责岗，避免双岗重复计数。
- **状态归一**（构建脚本内 `STATUS_MAP`）：

| 库内状态 | 页面状态 |
|---|---|
| 已完成 | 已完成 |
| 进行中 / 跟踪中 | 进行中 |
| 阻断 / 阻断-待授权 | 阻断-待授权 |
| 其他未知值 | 待启动 |

- **各岗工作记录**：从 `audit_log` 按岗去重 `task`，同一任务只留最新时间，每岗最多 8 条；是真实操作记录，不是在线心跳。

## 构建注入规则

- 模板三个占位符必须存在；缺失即中断构建。
- 数据内若含 `<!--` 或 `]]>`，直接中断构建（避免破坏 script 数据块语义），不静默出错。
- 内联 JSON 中 `</` 写成 `<\/`，防止提前闭合 `<script>`；解析后仍是 `/`。
- 台账 JSON 取最新前缀版本，排除 `draft`；无新版回退兜底文件。

## 已知坑与排障

### 浏览器实读（内置浏览器 / computer use）
- 直接 `tab.click(24)` 或 `getByRole('button', {name: '04 商机视图'})` 可能报 `[Element BUTTON class="tab"]` 失败；改用 `tab.pressKey('ArrowRight')` 连按切页。
- `getPageText()` 等只读返回需 `await gcu.write(...)` 包裹才回显；外层禁 `let/const`。
- 服务起初未启动时表现为连接被拒；用 `Start-Process` 拉起 `serve.py` 后再读页面。
- 临时进程未配开机自启；重启后需重新起服务。

### 隐私扫描口径（避免误报）
- 宽正则 `1[3-9]\d{9}` 会命中公告编号（如 `Z130000263300`、`HB2026114260010013`）和头条类 URL 路径数字（如 `/7715317574371721747/`），这些不是电话，须逐条甄别。
- “联系人”字样区分三类：脚注文案（“不展示标讯联系人与电话”）、审批/任务说明文案（“联系人后置”“库内无联系人”）、真实联系人姓名字段；只有第三类是隐私违规。
- 真正零容忍的是：`feed`/卡片里出现 contact/phone 键、联系人姓名、联系电话；编排脚本解析 verify 输出后把命中项标为待人工甄别，不自动判通过也不误报失败。

### 快照 / 构建
- `.gz` 产物若过期，`serve.py` 会回退未压缩传输；重建后必须跑 `serve.prepress`（或构建脚本内已调）刷新整张白名单压缩包。
- 台账截止日与页面不一致：先对 `cust_inq_match_*.json` 与公告更正公告；修匹配台账后必须重建，不能只改页面。
- `data.js` 被 `.gitignore` 忽略，不可强加入库。

### 报告渲染
- 报告 md 标题若带中文序号前缀（如「## 一、当日回原文核验新增」），提取正则要兼容 `##\s*(?:[一二三四五六七八九十]+、)?\s*标题`；只写死标题前缀会导致整段缺失。
- `render_report_html.py` 只读 md、只写 html，不回写业务库，不改动 export/build/verify 三连流程；生成后校验标签配对、无 `**`、无 `|---` 残留。

### 数据截止日
- 每次预检必须写明数据截止日（如 `v37_orders` 最大 `order_date`、`audit_log` 末条 `changed_at`）。
- 滞后/失效不得用旧闻顶替；无有效新增写 0 条并说明原因。
