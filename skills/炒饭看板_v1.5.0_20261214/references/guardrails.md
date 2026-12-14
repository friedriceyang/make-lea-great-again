# 验收闸与三道硬护栏（v1.4.0 · 2026-12-14）

> 背景：v1.3.0 之前 `verify_nightcity.py` 只有 26 行、18 行是 `print`，唯一一条断言查隐私，
> 且不带退出码判断——「验收通过」实际只是「打印完了」。本版把它改成会失败的闸门。

## 一、三道硬护栏

| 护栏 | 位置 | 规则 | 破坏后会发生什么 |
|---|---|---|---|
| 掐后门 | `publish_role.py` | 已删 `--only-db`：写库与重建不可分离 | 重建失败 → 回滚本次 `agent_tasks`+`audit_log` 写入，exit 3 |
| STALE 断言 | `build_nightcity.py` + `verify_nightcity.py` | 数据源超 SLA 必须在页面出血红条；临期天数一律按 `deadline` 现算 | 页面缺红条 → exit 2 |
| 口径归位 | `build_nightcity.py` + `verify_nightcity.py` + `sql/口径视图.sql` | 每个数字标 `can_sum`；未登记复合数字即失败；口径分叉必须显式登记为 `open` | 静默并存 / 未登记差额 → exit 2 |

## 二、四项断言（G1–G4）

- **G1 注入完整性**：`__D__` `__FY__` `__MAP__` `__STALEBAR__` 必须全部替换干净，残留即 FAIL。
- **G2 隐私**：无独立手机号（`(?<!\d)1[3-9]\d{9}(?!\d)`）、无 `"contact"`/`"phone"` 键、无结构化键值（`"联系人":`、`"联系电话":`、`"phone_mobile"`、`"mobile":`）、feed 内无隐私键。注意：页脚「不展示标讯联系人与电话」这类说明是合规文案，不参与判定。
- **G3 新鲜度**：`snapshot.freshness.modules` 里 stale=true 的模块必须在页面 `id="stale-bar" data-stale="..."` 中出现；未 stale 的不得误标。
- **G4 口径**：净额=正向+红冲；`metrics` 每条 `can_sum=false`；`metrics_policy.allow_sum` 必须为空；KPI 不得出现未登记 `composite`；库内视图与页面数字的差额若 >0.01 必须登记 `fy_net_gap`（`open: true`）。

失败统一 `exit 2`，明细逐条打印 `FAIL ...`。

## 三、新鲜度 SLA

| 模块 | 判定字段 | SLA（天） |
|---|---|---|
| inquiry 标讯台账 | `max(v37_inquiry.pub)` | 3 |
| orders 订单明细 | `max(v37_orders.order_date)` | 2 |
| backend 后台月度 | `max(backend_monthly.period)`（月初计龄） | 35 |

红条文案规则：`<模块><N> 天未更新（截止 <日期>）`，多模块用 `｜` 连接，末尾固定「这几块数字来自旧快照，引用前先补采」。

## 四、口径注册表（`snapshot.metrics`）

| id | 含义 | can_sum |
|---|---|---|
| `fy_net` | FY 净额（正向聚合 + 红冲） | false |
| `v37_row_amt` | v37 行金额（一单多 SKU 拆行，非去重订单额） | false |
| `backend_amt` | 后台实取金额（含取消/在途） | false |
| `backend_cnt` | 后台订单数 | false |
| `fy_net_gap` | v37 行金额与 FY 正向聚合之差（当前 7,717,936.19，`open: true` 待核） | false |

净额定义写在 `sql/口径视图.sql` 与 `v_src_v37_rows` / `v_src_orders_neg` 视图注释里，不写在 md 里。
换机器或新建库后，**先跑 `sql/口径视图.sql`**，否则 G4 查询视图会失败。

## 五、破坏性自检（改完必须实测，不许只看日志）

```powershell
# 1) 回滚：临时挪走验收脚本，跑一次发布，应 exit 3 且两表零残留
Rename-Item <中台>\scripts\verify_nightcity.py verify_nightcity.py.bak
python <中台>\scripts\publish_role.py --role 00 --title "回滚测试" --result "测试" --python "C:\Program Files\Python312\python.exe"
# 期望：重建失败，已回滚本次写入；exit 3；agent_tasks/audit_log 中 title 匹配 0 条
Rename-Item <中台>\scripts\verify_nightcity.py.bak verify_nightcity.py

# 2) G3：抹掉页面 data-stale 属性后复跑验收，应 exit 2 并列出 stale 模块 FAIL
python <中台>\scripts\verify_nightcity.py

# 3) 恢复：重建一次即可（build 会按 freshness 重新注入红条）
python <中台>\scripts\build_nightcity.py
```

## 六、已知未完成项

- 六岗共用一次物化（发布只 append 事件、看板定时物化）尚未做，当前每次发布各跑一遍三连。
- `fy_net_gap` 772 万差额待 05 杨炒锅逐条核（候选：中铁 571 单剔除、paper 45 行、客户缺失）。

## 三、上屏与对账（v1.4.2 / v1.5.0）

- **G5 上屏完整性**：当日 `agent_tasks` 必须全部进快照与页面；`today_n` 与库一致；页面含任务卡渲染；`tasks_today` 与 `generated_at` 同日。防的是「写进库、页面上看不见」。
- **G6 数字对账**：每岗当日最新一张任务卡必须有可核验产物（文件存在且非空）；声明的数量必须等于产物实测条目数；对不上即 FAIL。防的是「数字是编的」。

`reconcile_tasks.py` 只判不改：它不猜业务口径，声明「92 单」而文件里是 92 个客户，只标 MISMATCH 让人看，不替你判谁对。Markdown 不参与数字比对（条目数没有唯一口径），只验存在。

## 四、闸门演化：从 lint 到 test

| 版本 | 闸门实现 | 能挡住 | 挡不住 |
|---|---|---|---|
| v2.4.0 | 标题黑名单 + `result` 含 `isdigit()` | 「标讯巡检」这类状态词标题 | 「完成 999999 条」照样过——这是 lint |
| v2.5.0 | 产物路径白名单 + 数量对账 | 没有产物的卡、数量对不上的卡 | 产物存在但内容造假（需人工抽检） |

黑名单的固有问题：说得出名字的坏模式就能被绕开。明天有人写「巡检并核验 X 条」就过关了。白名单反过来——不给产物就不发卡，产物骗不了人。
