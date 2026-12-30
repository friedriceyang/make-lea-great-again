---
name: 炒饭看板
description: 00杨炒饭·销售作战指挥官视角的中台看板重建与验收编排。当需要把 01-06 各岗已落库/已落台账的产出汇总刷新到经营数据中台（夜城看板）、导出快照、构建单文件看板、跑验收四道闸、浏览器实读核对、归档日报留痕并提交 Git 时使用；触发词：炒饭看板、重建看板、中台刷新、导出快照、构建夜城、验收看板、看板上屏、中台流水线、各岗数据汇总、换机部署、开机自启、环境自检。本 skill 只做归集→重建→验收→留痕，不做各岗自己的采集、报价、外联任务；标讯采集走 01 杨炒面 / bid-radar，客户研究走 02，策略走 03，订单交付走 04，数据统计走 05 杨炒锅，复盘走 06。每日认知文章上屏走「每日认知拓展」skill。
---

> 版本 v1.7.0 ｜ 2026-12-30 ｜ 看板双端口口径：新增《对外看板：销售指挥台 V9.1（:8900）》一节；:8899 旧夜之城仅内部自动化验收；对外链接只由 `中台\scripts\dashboard_link.py` 生成并过 `--check` 闸门
> 前版 v1.6.0 ｜ 2026-12-24 ｜ 首页新增「每日推送」模块（维果茨基 ZPD 每日认知文章），`scripts/ingest_daily_push.py` 负责 md → daily_push.json → build → verify；G7 校验每日推送数据与页面同源
> 前版 v1.5.0 ｜ 新增 G5 中英对照闸（创新项目 `desc_zh` 全覆盖）；上屏链路仍为任务卡直读 agent_tasks

# 炒饭看板：中台看板重建与验收编排

## 定位

中台是**唯一可信源 SQLite**，各岗产出先落 `ops.db` 或只读台账 JSON，再由本流水线统一导出、构建、验收、上屏。本 skill 不替各岗干活，也不重复采集；只负责把已有产物变成可核验的看板。

## 三道硬护栏（v1.4.0）

1. **掐后门**：`publish_role.py` 已删 `--only-db`，重建失败自动回滚本次写库并 `exit 3`——写库与上屏不可分离。
2. **STALE 断言**：数据源超 SLA（标讯 3 天 / 订单 2 天 / 后台 35 天）页面必出血红条；标讯临期天数一律按 `deadline` 现算，不读台账 `days_left`。
3. **口径归位**：`snapshot.metrics` 每个数字标 `can_sum=false`；未登记复合数字、未登记的差额，验收直接失败。

验收 28 项断言分 G1 注入 / G2 隐私 / G3 新鲜度 / G4 口径，失败统一 `exit 2`。破坏性自检步骤、SLA 表、口径注册表、`fy_net_gap` 待核事项见 `references/guardrails.md`。

## 版本评审门（v1.4.1）

改版前先跑 `scripts/release_review.py --since <基线rev> --version vX.Y.Z` 生成取证包，再按 `references/release-review.md` 五问出结论（放行/带条件放行/打回）。**打回状态不得推送、不得上屏。** 它判机制方向，不替代 G1–G4 判数据对错。


- 会做：预检（新鲜度/口径）→ 导快照 → 构建注入 → 四道闸验收 → 浏览器实读 → 归档留痕 → 按纪律提交 Git。
- 不做：联客、报价、承诺供货/价格/交期、写业务表、改既有业务脚本口径、个人版内容入库。

## 目录与默认路径

```
中台根（默认，可用 --root 覆盖）
D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台
├─ data\
│  ├─ ops.db                     唯一可信源（只读）
│  ├─ snapshot.json              只读展示导出（三连产物）
│  ├─ data.js                    legacy 兼容导出，.gitignore 排除
│  ├─ inquiry_collect_YYYYMMDD.json   01 标讯台账（只读 JSON）
│  ├─ cust_inq_match_YYYYMMDD.json   客户匹配台账（只读 JSON）
│  ├─ 认知文章_YYYYMMDD.md            每日认知拓展文章（front matter + 正文）
│  ├─ 学习索引.md                      每日认知主题去重与难度状态
│  └─ customer_strategy_20261203.json / customer_roster_20261203.json  兜底台账
├─ lib\store.py                  写入 API + export_snapshot()
├─ scripts\
│  ├─ export_snapshot.py         ① 导快照
│  ├─ build_nightcity.py         ② 转契约 + 注入模板 + 同步根首页 + gzip
│  ├─ verify_nightcity.py        ③ 四道闸验收（含 G7 每日推送）
│  ├─ ingest_daily_push.py       ④ 每日认知 md → daily_push.json → build → verify
│  └─ render_report_html.py      ⑤ 报告 md → html 预览（只读 md，只写 html）
├─ nightcity\
│  ├─ src\template.html          模板，含 __D__ / __FY__ / __MAP__ 占位符
│  ├─ data\snapshot.json、fy.json、daily_push.json
│  └─ dist\index.html            单文件看板
├─ reports\                      晨间扫描 / 商机更新 / 日报 md+html 归档
└─ serve.py                      本地服务，端口 8899（旧夜之城 V3.4，仅内部自动化验收；对外看板是 D:\MLGA\lea-command 的销售指挥台 V9.1 :8900）
```

> 中台业务脚本已改为可移植：`ROOT` 优先取环境变量 `MLGA_ROOT`，否则从 `__file__` 推导，整目录搬走即可用；不再需要手改路径常量（历史一次性脚本 `backfill_*` / `probe_*` 仍带硬编码，属归档用途，不参与日常流水线）。

## 快速开始

Python 解释器自动探测（`--python` 可覆盖），无需记固定路径。

```powershell
# 0) 环境自检：一条命令判断这台机器能不能跑
python <skill>\scripts\doctor.py

# 1) 只读预检：各岗最近写入时间、任务状态分布、数据截止日（不写任何文件）
python <skill>\scripts\audit_freshness.py

# 2) 三连重建 + 验收：导快照 → 构建注入 → 四道闸
python <skill>\scripts\dashboard_refresh.py --stage all

# 2.5) 队员自助发布（六岗各自收工即调，替代"等 00 统一重建"）
python <中台根>\scripts\publish_role.py --role 01 --title "全国盘标讯采集" --result "新增 3 条"
python <中台根>\scripts\auto_refresh.py --dry-run     # 兜底：库比快照新才重建（计划任务每 10 分钟跑）

# 3) 拉起看板服务（已起则跳过，幂等）
powershell -ExecutionPolicy Bypass -File <skill>\scripts\serve_launch.ps1

# 4) 开机自启：装机一次，登录即拉起
powershell -ExecutionPolicy Bypass -File <skill>\scripts\autostart.ps1 -Action install
powershell -ExecutionPolicy Bypass -File <skill>\scripts\autostart.ps1 -Action status
```

`dashboard_refresh.py` 不启动服务、不提交 Git；这两步另按下面流程执行并留痕。

## 对外看板：销售指挥台 V9.1（:8900 · 2026-12-30 起）

中台有两块屏，端口和用途写死，不得混用：

| 看板 | 地址 | 部署 / 入口 | 用途 |
|---|---|---|---|
| 炒炒军团 · 销售指挥台 V9.1（对外唯一） | 本机 `http://127.0.0.1:8900/` ｜ 局域网 `http://<本机当前以太网 IP>:8900/`（2026-12-30 实测 `192.168.230.9`） | 部署目录 `D:\MLGA\lea-command\`；`public\index.html` 由 `sync_dashboard.ps1 -Force` 从 `中台\nightcity\data\snapshot.json` 重建；`start_dashboard.ps1` 起 `http.server 8900 --bind 0.0.0.0` | 群消息、经营简报、对外汇报里唯一可写的「中台看板」链接 |
| 旧夜之城 V3.4（内部验收） | `http://127.0.0.1:8899/` | 中台根 `serve.py` | 只给 `audit_screen_up.py`、`verify_nightcity.py`、浏览器实读验收等内部脚本用，不得写进对外文本 |

```powershell
# 快照 → 销售指挥台（-Force 强制重建）
powershell -NoProfile -File D:\MLGA\lea-command\sync_dashboard.ps1 -Force
# 打印唯一合法的「中台看板：…」一行（自动取当前以太网 IP + 实测 8900 标题 + 校验页面不落后于快照）
python "<中台根>\scripts\dashboard_link.py"
# 发送前闸门：文本含 8899、过期 IP 或缺少 8900 链接 → 退出码 2，禁止发送
python "<中台根>\scripts\dashboard_link.py" --check "<文本txt>"
```

- 验收判据：`dashboard_link.py` 退出码 0（127.0.0.1:8900 与局域网 8900 均 200、标题含「销售指挥台」、页面 mtime ≥ 快照 mtime）。
- 禁止：手写 IP/端口、把 `:8899` 当对外看板链接、跳过 `--check` 直接交杨炒糕推群。

## 一键部署（推荐给其他智能体/其他机器）

```powershell
# ① 中台包已在本地（内网/U盘/私有仓库）→ 一步装完复制+自检+自启+起服务
powershell -ExecutionPolicy Bypass -File <skill>\scripts\deploy.ps1 -Source "<中台包.zip|目录>" -Root "<目标路径>"

# ② 中台已在本地，只装环境与自启
powershell -ExecutionPolicy Bypass -File <skill>\scripts\deploy.ps1 -Root "<中台根>"

# ③ 只体检不动手
powershell -ExecutionPolicy Bypass -File <skill>\scripts\deploy.ps1 -Root "<中台根>" -DryRun

# 打私有分发中台包（含 ops.db，禁止上传公开仓库）
powershell -ExecutionPolicy Bypass -File <skill>\scripts\pack_kit.ps1
```

`deploy.ps1` 自己会做六步：准备目录（含解压后自动拍平嵌套）→ 校验 `ops.db`（缺则直接判失败，不出半套环境）→ `doctor.py` → `autostart.ps1 install` → `serve_launch.ps1` → HTTP 200 校验。可加 `-NoAutostart` / `-NoService` / `-Force` / `-Port`。

**公开仓库能给什么、不能给什么**（重要）：

| 内容 | 公开仓库（GitHub） | 必须单独搬运 |
|---|---|---|
| skill 本体（SKILL.md + 6 类脚本） | ✅ 已入库 | — |
| 中台代码（scripts/lib/serve.py/模板/dist） | ✅ 已入库 | — |
| `data/ops.db`（客户 77、订单、金额） | ❌ 不入库 | 私有包 / 内网 / U 盘 / 私有仓库 |
| 含收货电话的台账与 csv | ❌ 不入库 | 同上 |
| 个人版日报与热点 json | ❌ 不入库 | 仅本人 |

所以「其他智能体一键部署」的正确分工是：**代码从 GitHub 拉，数据用私有包传**。`deploy.ps1 -Source <私有包>` 把两者合到一步；若只给代码不给 ops.db，脚本会在第 2 步明确 FAIL 并说明原因，不会假装部署成功。

## 路径解析（换机器 / 换目录的关键）

中台根与解释器都不写死，按优先级解析，先命中先用：

| 项 | 优先级 |
|---|---|
| 中台根 | `--root` → 环境变量 `MLGA_ROOT` → `<skill>\.mlga_root` 或 `./.mlga_root` → 已知默认路径 |
| 解释器 | `--python` / `MLGA_PYTHON` → 当前解释器 → `C:\Program Files\Python312|311|310` → `LOCALAPPDATA\Programs\Python` → PATH 里的 `python` / `python3` / `py` |

- 中台脚本自身（build/verify/export 等）用 `__file__` 推导根目录，**整目录搬走即可用**，无需改代码。
- 判"是不是中台根"要过 `mlga_root.py` 的必备文件校验，不全就明确报缺哪几个，不会误跑。

## 换机部署三步（详见 references/portability.md）

```powershell
# ① 把中台目录整份拷到新机器（含 data\ data\nightcity\ lib\ scripts\ serve.py）
# ② 指路 + 自检
python <skill>\scripts\doctor.py --root "<新中台根>"
# ③ 装机自启（同时把根写入 MLGA_ROOT 与 .mlga_root）
powershell -ExecutionPolicy Bypass -File <skill>\scripts\autostart.ps1 -Action install -Root "<新中台根>"
```

`doctor.py` 全 PASS 才可交付；FAIL 项按其提示补，不会带着半套环境上线。

## 流水线五段（详见 references/pipeline.md）

1. **预检**：库与关键文件是否齐备；各岗 `audit_log` 最新时间是否陈旧；台账 JSON 是否为最新一日；写出数据截止日。
2. **导快照**：`export_snapshot.py` → `Store.export_snapshot()` 全表只读导出 `data/snapshot.json` 与 `data/data.js`；当月业绩行由 `v37_orders` 实时聚合（`src: v37_live`）。
3. **构建注入**：`build_nightcity.py` 把快照转成夜城契约（`nightcity/data/snapshot.json`、`fy.json`），注入模板占位符，产出 `nightcity/dist/index.html`，复制为中台根 `index.html`，再由 `serve.prepress` 重打 `.gz`。
4. **四道闸验收**：`verify_nightcity.py` 校验占位符清零、手机号/`contact`/`phone` 字段为零、七岗 role 键齐全、KPI/feed/FY 净额对平。任一闸不过，不得同步根首页、不得推 Git。
5. **浏览器实读 + 归档**：起 `serve.py` 后用浏览器读页面真文本，把关键数字回台账逐项核对；归档 `reports\晨间扫描_YYYYMMDD.md`、`reports\商机更新_YYYYMMDD.md`，再跑 `render_report_html.py --date YYYYMMDD` 出配套 html；验收通过才按 redlines.md 的纪律提交。
6. **每日推送（v1.6.0）**：每日认知文章写入 `reports\认知文章_YYYYMMDD.md` 后，跑 `scripts\ingest_daily_push.py --file <md>`：写 `nightcity\data\daily_push.json` → build → verify（G7）。首页「经营总览」在晶体舞台与地图之间展示「每日推送」，点「展开全文」复用资讯弹窗看正文、3 道检验题和参考来源。写作纪律走 `每日认知拓展` skill。

## 四道闸 + G5 附加闸（验收红线）

| 闸 | 标准 | 不通过处置 |
|---|---|---|
| 占位符 | `__D__` / `__FY__` / `__MAP__` 在产物中零残留 | 回查模板与构建脚本 |
| 隐私 | `feed` 内无 contact/phone 键；真实联系人姓名/电话字段零出现。宽手机号正则命中须人工甄别（公告编号、URL 路径数字常见误报）；脚注与说明文案中的“联系人”不是字段 | 确认真实隐私后剥离重建，禁止带联系人上屏 |
| 岗位齐全 | 七岗 role 键齐全；联岗按主责归并；状态归一一致 | 回查 `agent_tasks` 写入 |
| 口径对平 | KPI 商机数、feed 条数、FY 正负净额与台账一致；三套业绩口径并列不相加 | 定位口径差异，不接受构建日志自证 |
| **G5 中英对照** | 「创新项目」20 条卡片必须 `desc`(英文) + `desc_zh`(中文) 双行齐备；`innov.json` 的 `missing_zh` 为空数组 | 缺中文视为数据缺陷，退回 01 杨炒面补 `fetch_innov.py` 的 ZH 字典后重跑，不许前端回退英文当交付 |

## 红线与入库纪律（详见 references/redlines.md）

- 只读公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记「待核」，不记符合。
- 验收通过才提交 Git；禁 `git add -A`，显式列文件；push 走代理 `http://127.0.0.1:10808`；落后先 rebase，禁强推。
- 不入库：`ops.db`、`data.js`、各类 `.bak/.db` 备份、BI 截图、个人版日报（`炒面日报_*`）、`热点_*`、xlsx。
- 取数失败、后台登录态失效、数据滞后，必须写明阻断原因与数据截止日；当日无新增写 0 条，不复制旧闻充数；采集失败、脚本失败、数字不一致如实报告失败环节，不谎报已生成。

## 参考文件

- `references/pipeline.md`：目录契约、数据流、口径定义、岗位归属与状态归一、已知坑与排障。
- `references/redlines.md`：授权边界、入库白/黑名单、Git 纪律、失败与滞后报告口径、数据分级标注。
- `references/portability.md`：换机器 / 换 agent 平台的部署与迁移、开机自启机制、自检项与排错。

## 脚本清单

| 脚本 | 作用 | 是否写入业务数据 |
|---|---|---|
| `mlga_root.py` | 根目录与解释器解析（被其他脚本 import） | 否 |
| `doctor.py` | 环境自检：根/文件/库/模板/端口/自启/Git | 否 |
| `audit_freshness.py` | 各岗新鲜度、任务状态、数据截止日 | 否（只读库） |
| `dashboard_refresh.py` | 预检→导快照→构建→验收 编排 | 否（调既有脚本） |
| `serve_launch.ps1` | 幂等静默拉起 8899 旧夜之城（内部验收用；对外指挥台用 `D:\MLGA\lea-command\start_dashboard.ps1`），写 `backup\serve_log.txt` | 否 |
| `autostart.ps1` | `install` / `status` / `uninstall` / `test` | 仅写启动项与 `MLGA_ROOT` |

> 中台侧脚本（非本 skill 目录）：`<中台根>\scripts\ingest_daily_push.py` 负责每日认知 md → `nightcity\data\daily_push.json` → build → verify；`verify_nightcity.py` 已加 G7 每日推送闸。

## 变更日志 2026-12-30（v1.6.0 → v1.7.0 · 看板链接口径）

1. 新增《对外看板：销售指挥台 V9.1（:8900 · 2026-12-30 起）》：双屏分工表 + `sync_dashboard.ps1 -Force` / `dashboard_link.py` / `--check` 三条命令 + 验收判据。
2. 目录树与脚本清单标注 `serve.py`、`serve_launch.ps1` 的 8899 仅内部自动化验收；对外看板为 `D:\MLGA\lea-command` 的 V9.1 :8900。
3. 起因：2026-12-30 17:20 企微简报误附 `:8899` 与失效 IP `192.168.35.84`。
4. 其余流程、四道闸与红线未改。
