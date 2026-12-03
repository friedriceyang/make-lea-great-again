# bid-radar 搜标评标雷达 · 杨炒面调用手册

> 归属岗位：01 杨炒面 · 商机获客专员
> 入库日期：2026-12-01　　技能版本：随包交付版（`agent_created`）
> 技能安装位置：`.user_skills\bid-radar`（用户技能，主会话可直接加载）
> 本手册是"怎么调起来"的操作卡；完整业务口径以技能内 `references\口径与红线.md` 为准。

---

## 一、这个工具解决什么

把"人工翻网站找标"变成"系统盯盘 + 逐条核验"：

1. **能力 A 盯盘底座**：一个「区域 × 行业」一个工作空间，渠道逐站实抓验证，按小时跑一轮，出《标讯速递》与甲方备案池。
2. **能力 B 跨行业搜索**：按行业/产品/区域联网搜标，逐条回原文核验，出九列 Excel 清单 + HTML 分析报告。

最高红线：**实查网址 + 实抓一次真拿到标讯才算数；查不到就说"暂未核实"，不编站名、不凑数。**

## 二、运行前置（Windows 本机）

| 项 | 状态 | 说明 |
|---|---|---|
| Python | 3.13.18 ✅ | 脚本要求 3.10+ |
| openpyxl | 3.1.5 ✅ | 生成 Excel 用 |
| bash | Git Bash 已装，但**不在 PATH** ⚠ | 每轮盯盘前必须把 `C:\Program Files\Git\bin` 加进 PATH |

每轮执行前先设一次（PowerShell）：

```powershell
$env:PATH = "C:\Program Files\Git\bin;" + $env:PATH
```

不加会报 `FileNotFoundError: bash`——不是脚本坏了，是缺 shell。

## 三、能力 A：跑一轮盯盘（最常用）

```powershell
$env:PATH = "C:\Program Files\Git\bin;" + $env:PATH
$core = "C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\bid-radar\scripts\tender_core"
$out  = "D:\makeleagreatagain\03_业务数据\标讯雷达\辽宁_军政企"
$env:WORK_DIR=$out; $env:REGION_FILE="$out\region.json"; $env:INDUSTRY_FILE="$out\industry.json"; $env:ROSTER_FILE="$out\roster.json"

python "$core\scheduler.py"            # 小时档一轮
python "$core\scheduler.py" --once --full   # 正式轮（出 HTML 报告）
```

跑完读四个数：`渠道直抓_原始_<日期>.csv` → `候选_当日_<日期>.csv` → `标讯池_打标匹配评级_<日期>.csv` → `标讯速递_今日.md`。

汇报口径固定：**抓回 X 条 → 候选 Y 条 → 进池 Z 条 → 速递 N 条可投**。0 条属口径正常，不放宽凑数。

## 四、能力 B：要一份 Excel 清单 + 报告

```powershell
python "<技能>\scripts\generate_list.py" data.json --out "<输出目录>\有效标讯清单_20261201.xlsx"
```

`data.json` 结构见 `<技能>\assets\data_example.json`（rows 12 列 / leads 9 列 / products 5 列 / diff 3 列 / notes 2 列）。
两个截止必须分开：**获取文件（购标）截止 ≠ 投标截止**；购标已关的只能列 B 类。

## 五、日常维护命令

| 目的 | 命令 |
|---|---|
| 补一条渠道（实抓通过才生效） | `verify_channel.py --url <网址> --name <站点名>` |
| 看渠道状态 | `verify_channel.py --list` |
| 重验某站 | `verify_channel.py --id <标识>` |
| 加单个甲方 | `init_workspace.py add-buyer --name "<名称>" --out <空间>` |
| 整份导入靶单 | `init_workspace.py import-roster --file <csv> --out <空间>` |
| 甲方池按天归并 | `init_workspace.py daily-rollup --out <空间>` |
| 改频率 | `init_workspace.py set-frequency --out <空间> --minutes 60` |
| 看实例状态 | `init_workspace.py status --out <空间>` |

## 六、已建实例：辽宁 · 军政企

| 项 | 值 |
|---|---|
| 工作空间 | `D:\makeleagreatagain\03_业务数据\标讯雷达\辽宁_军政企` |
| 区域 | 辽宁省（14 地级市） |
| 行业 | 军政企 |
| 链路 | B（不判名单完整性，从标讯反推甲方） |
| 渠道 | **生效 8 个**：国义招标 100、金采网 66、中国招标投标网 28、诚E招 30、华润守正 30、全国公共资源交易平台 22、邮E招 8、优质采云 42 |
| 未生效 5 个 | 采联集团、南方招标与采购交易平台（0 条）；辽宁政府采购网、辽宁省公共资源交易网、军队采购网（见下节） |
| 首轮试跑 | 2026-12-01 · **顺畅**：抓回 326 → 候选 31 → 进池 11 → 速递可投 0 |
| 搜标频率 | 未设置（首轮已顺畅，可按需设 60 分钟） |

**为什么首轮可投是 0**：8 个生效站都是全国跨行业平台，辽宁本地站还没接入，池里 11 条全被判 C（属地/目录/时限不符）。这是口径正常，不是故障。

## 七、未接入的 3 个本地站（如实留白）

| 站点 | 实抓结果 | 原因 | 处置 |
|---|---|---|---|
| 辽宁政府采购网 `www.ccgp-liaoning.gov.cn` | 0 条 | 首页非公告列表，公告列表需站内参数 | 已登记，未生效；待补站内列表规则 |
| 辽宁省公共资源交易网 `ggzy.ln.gov.cn/jyfb/lns/zfcg/cggg/` | 抓到 3 条但解析 0 | 列表由 JS 异步渲染（layui），HTML 抠取规则不适用 | 已登记，未生效；需按其站内接口补规则 |
| 军队采购网 `www.plap.mil.cn/.../cggg/index.html` | 0 条 | 页面 68KB，列表走 XHR 接口，HTML 里无静态条目 | 已登记，未生效；需按接口补规则 |

按红线处理：**不硬写生效、不编数据**。军队公告目前仍走 `web_fetch` 人工/agent 抓取 + 手工登记到待核清单。

## 八、随包缺陷与已修项

**已修（2026-12-01）**：`scripts/tender_core/instcfg.py` 的 `asset()` 只找 `<scripts>\通用标准\`，而包里通用标准在 `assets\通用标准\`，导致业绩对碰报 `FileNotFoundError: 业绩库_索引.json`，每轮静默跳过业绩对碰。
修法：`asset()` 增加 `../assets/通用标准/` 兜底查找。修后复跑：`业绩库 216 合同` 正常读入。

**未修但须知**：
- `scheduler.py` 依赖系统 `bash`，Windows 上须手动加 PATH（见第二节）。
- 5 个本地/行业站未生效，属规则缺口，不是数据缺口。

## 九、与岗位口径的对接（重要）

| bid-radar 口径 | 我方口径 | 关系 |
|---|---|---|
| A / B / B- / C（能不能投） | A / B / C / D（值不值得跟） | **并列输出，互不替代** |
| 进池（通过筛选） | 进商机池（三核 + 杨炒饭批准） | **进池 ≠ 进商机池** |
| 标讯池、速递、甲方备案池 | 商机台账、客户档案 | 目录分离，不得混写 |

产物落位：标讯雷达 → `03_业务数据\标讯雷达\<区域>_<行业>\`；正式商机 → `03_业务数据\商机档案\`。

## 十、全国盘（2026-12-01 定调：**默认唯一扫描盘**，不限东北、不限单省）

> 日常找商机一律只跑全国盘，**不再按单省建盘**。辽宁盘等老区域盘转只读存档，只在被点名"深挖某省"时启用。

用 `--nationwide` 建盘，`exclude_provinces` 自动置空。**这是全国盘成立的前提**：留着省外排除词，全国标会被整体判成「省外」静默剔除，池 0 条且不报错。

```powershell
python "$core\init_workspace.py" init --nationwide --industry 军政企电商物资 --out "D:\makeleagreatagain\03_业务数据\标讯雷达\全国_军政企电商物资"
python "$core\init_workspace.py" bootstrap --out "<空间>"
python "$core\init_workspace.py" first-run --out "<空间>" --run
```

已建：`全国_军政企电商物资`，2026-12-01 首轮 **顺畅**（抓回 326 → 候选 30 → 进池 10 → 可投 0，1 条时限未披露）。

两条口径必须记牢：
1. **业务面不是收录门槛**。军政企、电商、物资、框架协议只是标签，收录仍按四类「明确不做」黑名单，只影响评级排序。
2. **全国盘是默认盘，区域盘只在点名深挖时用**。日常不建单省盘、不加 `--province`；两盘产物不合并。
3. **日后跑法**：直接 `scheduler.py --once`（或 `--once --full`）打全国盘即可，不用再问"看哪个省"。

## 十一、情报源矩阵（2026-12-01 新增）

五层信源，可信度从高到低：

| 层 | 抓什么 | 能不能当投标依据 |
|---|---|---|
| L1 官方公告 | 公告正文、编号、两段截止 | 能（唯一核验源） |
| L2 电商与电子卖场 | 政采云、京东慧采、军网商城的供应商征集/入围/协议供货通知 | 能，需回平台公告页核对 |
| L3 框架协议与集采 | 征集公告、入围结果 | 能，重点看入围名单 |
| L4 公众号与自媒体 | 项目预告、行业动向 | **不能**，只作 L2 线索 |
| L5 峰会与展会 | 展会日历、参会单位 | **不能**，只作接触点 |

- 公众号用检索发现：`site:mp.weixin.qq.com 军政企 采购 物资`，不预设账号名、不编账号。
- 峰会日历：`03_业务数据\标讯雷达\情报源矩阵\峰会日历.md`，档期一律以主办方官网为准。
- 信源清单：`03_业务数据\标讯雷达\情报源矩阵\信源清单.json`，标了「已验证／待实抓／待补链接」。
- 线索三级：L1 可核验公告（三核后可入池）、L2 有主体无公告（只进观察）、L3 趋势峰会（只进情报库）。**线索数不计商机数。**

## 十二、LEA 资质评标（2026-12-01 新增，搜完必跑）

搜完标不评标等于没搜——标题好看、资质不够，报名就是浪费钱。

```powershell
$env:PATH = "C:\Program Files\Git\bin;" + $env:PATH
$core = "$env:USERPROFILE\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\bid-radar\scripts\tender_core"
$out  = "D:\makeleagreatagain\03_业务数据\标讯雷达\全国_军政企电商物资"
$env:WORK_DIR=$out; $env:REGION_FILE="$out\region.json"; $env:INDUSTRY_FILE="$out\industry.json"; $env:ROSTER_FILE="$out\roster.json"
python "$core\lea_review.py"                                    # 取本实例最新池
python "$core\lea_review.py" --pool 池.csv --out 结果.csv        # 指定池
python "$core\lea_review.py" --date 2026-12-15                  # 换基准日重判
```

四道闸：**硬门槛 → 品类 → 资质 → 时效**，命中前一道直接 C。输出在原池追加 9 列（LEA品类级/命中类/资质判定/硬门槛/时效/评级/可投/阻断项/理由），按 A→A-→B→B-→C 排序。

**首轮实测**（全国盘 10 条，2026-12-01）：A- 2 / C 8，可投 0、待核 2。
- A-：红塔证券 2026-2028 工作服装集采（劳保 A 级）、相王府宾馆粮油坚果礼盒询比（营销物品 A 级），两条均因"报名未披露 + 公告摘要无资质条款"降为待核。
- C 8 条：尾矿库加工、阀体分装、皮带输送、环境整治、车架吊具、煤采购、废品出售、膨润土集采，均为目录外。

**验过会拦的**：要求"生产厂家投标不接受代理"→ 命中 G1 直接 C；营具项目要求 ISO9001 但开标 12-20（证书 12-12 到期）→ 判不满足 C；复印纸项目 → 目录外 C。

**当前最急的事**：ISO9001/14001/45001 三证 2026-12-12 到期、诚信证 12-03 到期。12-12 之后开标的政采项目基本都要求 ISO9001，现在只剩 11 天窗口，换证要马上推。

**待拍板**：复印纸/耗材/办公设备/电脑不在《LEA产品目录》内，按原文一律 C。这两类是主营，是否补入 A 级需业务定；未定之前不许放宽。

## 十三、下一批待办

1. **补 L1 关键站**：军队采购网、中国政府采购网、中央政府采购网、各省集采中心——这几类能给出报名截止，补上才可能把可投从 0 拉起来。
2. **补 L2 电商入口**：政采云、京东慧采、军网商城的供应商征集页，实抓通过才登记。
3. **公众号情报首轮**：按检索式抓一轮，产出《线索_YYYYMMDD.md》，每条标来源与抓取日。
4. **频率与自动任务**：确认 60 分钟后建一条盯盘任务（脚本只出配置卡，任务由会话建）。
5. **靶单**：导入军政企客户靶单，打开客户对碰；未导入前不得说「客户对碰已完成」。
