# 炒炒军团业务技能包（可复用版 v2.9.0）

> 一组可直接复用的销售后台操作技能：选品、SKU 归属/借用查询、纸品报价、BI 看板截图标注、订单导出、店铺库存/限区域、企微消息转发。
> **本包不含任何账号密码、登录态、个人姓名、店铺账号/手机号等私有信息**；首次使用由你填入自己的账号密码与业务员信息即可启用。

**包内技能版本**：`1查商品` v2.4.0 · `2查借用` v2.9.0 · `3查纸品` **v1.2.2**（2026-12-17 更新） · `4查BI` v1.2.0 · `军网京东订单` · `库存区域` · `杨炒糕`。

---

## 一、快速启用（3 步）

### 1. 装依赖
按用到的技能安装 Python 依赖（建议 Python 3.10+）：

```bash
# 通用：选品 / 归属 / 报价
pip install requests openpyxl pillow

# 4查BI 额外需要
pip install playwright && python -m playwright install chromium
```

### 2. 填自己的账号与业务员信息
每个技能包目录下都有一份 `config.example.json`（订单技能为 `config/account.example.json`）：
- 复制为 `config.json`（订单技能复制为 `config/account.json`），填入你自己的账号密码；
- `my_name` 填你自己的业务员姓名（用于归属/借用判定）；
- 1查商品 / 2查借用 也可**首次运行脚本时按提示交互输入**，输入后会自动写入本地 `config.json`。

> `config.json`、`.session.json`、`.bi_state.json` 都是本机私有文件，**不要随包分发、不要贴进报告/截图/对外消息**。

### 3. 安装技能到客户端
在各技能包目录运行：

```bash
python install.py            # 自动探测 Doubao / DoubaoWork 的 .user_skills 目录
python install.py <技能目录>   # 或手动指定安装目录
```

装完重启客户端，按各技能的触发词直接对话使用。

---

## 二、包内目录结构

```
炒炒军团技能包_v2.9.0_20261225/
├── README.md                         # 本说明
├── 1查商品/                          # 京东商品库选品
│   ├── install.py                   # 一键安装脚本
│   ├── README.md
│   ├── config.example.json           # 账号 / 业务员名模板（复制为 config.json）
│   ├── assets/品牌品线到期.json        # 占位模板（内部授权台账不随包，用脚本重建，见 data/）
│   ├── data/                         # 私有品线表 xlsx 目录（不随包、不入库，说明见目录内 README）
│   ├── scripts/                      # 脚本包（gct_common.py 公共登录/查询模块）
│   └── skills/1查商品/SKILL.md       # 技能描述与使用规则
├── 2查借用/                          # SKU 归属与京东借用查询（深色 HTML 归属表 + 纯文本 + 两份 XLSX）
│   ├── install.py
│   ├── README.md
│   ├── config.example.json
│   ├── assets/品牌品线到期.json        # 占位模板（内部授权台账不随包，用脚本重建，见 data/）
│   ├── data/                         # 私有品线表 xlsx 目录（不随包、不入库，说明见目录内 README）
│   ├── scripts/                      # html_table / sku_query / sku_text / sku_table / sku_xlsx / fill_qty 等
│   └── skills/2查借用/SKILL.md
├── 3查纸品/                          # 天章纸品报价查询（v1.2.2）
│   ├── install.py
│   ├── assets/copy_page.html         # 一键复制报价网页模板
│   ├── data/                         # 私有价格体系表 xlsx 目录（不随包、不入库，说明见目录内 README）
│   ├── scripts/                      # tango_quote.py 报价 / make_copy_page.py 生成网页
│   └── skills/3查纸品/SKILL.md       # 每次报价必出纯文本 + 复制台，附三行固定脚注
├── 4查BI/                            # BI 看板截图 + 黄框标注
│   ├── install.py
│   ├── README.md
│   ├── config.example.json           # BI 地址 / 账号 / 密码模板
│   ├── config/annotate_presets.json  # 框选目标与坐标配置（默认不框任何人/部门）
│   ├── scripts/                      # bi_dashboards.py 截图 / annotate_bi.py 标注
│   └── skills/4查BI/SKILL.md
├── 军网京东订单/                      # G采通后台订单查询导出
│   ├── SKILL.md
│   ├── agents/doubao.yaml
│   ├── config/account.example.json   # 后台登录名 / 密码模板（复制为 account.json）
│   ├── references/api_reference.md   # 接口地址 / 参数 / 字段表
│   └── scripts/build_order_table.py  # 订单 JSON → 排序表格（纯本地后处理）
├── 库存区域/                         # 京东店铺加库存 / 限售卖区域
│   ├── SKILL.md
│   ├── agents/doubao.yaml
│   ├── references/shops.md            # 店铺字段说明（不内置账号/手机/采销人名）
│   ├── data/                         # 私有店铺账户密码表 xlsx 目录（不随包、不入库，说明见目录内 README）
│   └── scripts/read_shops.py         # 从本地店铺表 xlsx 现查清单
└── 杨炒糕/                           # 企微机器人消息转发通道
    ├── SKILL.md
    ├── agents/doubao.yaml / openai.yaml
    └── scripts/send-verbatim.ps1     # 长文逐字转发脚本
```

---

## 三、各技能配置项一览

| 技能 | 凭证 / 配置项 | 数据源 / 目标 | 说明 |
|---|---|---|---|
| 1查商品 | `accounts.customer`（商品库账号）、`accounts.manage`（后台账号）、`my_name`、`shop_priority`、`shops.map/org_word` | 商品库 g3.tlwok.com / 后台 g3-manage | 两套账号不同，不可混用；首次运行可交互输入 |
| 2查借用 | `accounts.manage`（后台账号）、`my_name`、`shop_priority`、`shops.map/org_word` | G采通报备记录 | 借用判定只认「本人发起 + 未失效」的单 |
| 3查纸品 | 无账号；价格体系表 xlsx | 军网表为准，标准库交叉核对；每次报价固定产出纯文本采购信息 + 一键复制网页，底部带三行固定脚注 | 见下方环境变量，表路径可用 `--mj` / `--std` 指定 |
| 4查BI | `bi.url`、`bi.user`、`bi.pwd` | OurwayBI 看板 | 框选目标在 `config/annotate_presets.json` 的 `defaults` 配置，留空则不框选 |
| 军网京东订单 | `username`、`password`（后台登录名） | G采通后台接口 | 只读查询，不做分配/售后等写操作 |
| 库存区域 | 本地店铺账户密码表 xlsx | 京东 KA 厂直自营后台 | 账号密码不从技能留存，运行时现查源表 |
| 杨炒糕 | 企微 CLI 登录态（wecom-cli 授权） | 指定企微群 | 群名由 `-Group` 或环境变量 `WECOM_GROUP` 指定，不预设 |

### 业务员 / 目标选择（均不写死）
- **业务员姓名**：填在 `config.json` 的 `my_name`；首次运行留空会询问。归属、借用、查询人等口径都以该姓名为准。
- **BI 框选目标**：`annotate_presets.json → defaults.sa00 / spl05` 留空数组 = 不自动框选；需要时填业务员姓名 / 部门名，或运行时用 `--preset 看板:目标` 指定。
- **店铺选择**：由 `read_shops.py --match 关键词` 从本地店铺表现查，按「简称 + 类目」双匹配，不内置店铺账号。
- **店铺优先级 / 名称映射**：`config.json` 的 `shop_priority`（店铺优先顺序列表）、`shops.map`（店铺全称→品线表简称）、`shops.org_word`（机构前缀词→简称）；团队店铺新增时在配置里补，无需改代码。

---

## 四、环境变量（可选，用于指定本机数据目录）

| 变量 | 作用 | 适用技能 |
|---|---|---|
| `TANGO_DATA_DIR` | 纸品价格体系表所在目录 | 3查纸品 |
| `TANGO_SHOPS_XLSX` | 店铺账户密码表 xlsx 路径 | 库存区域 |
| `TANGO_CATEGORY_XLSX` | JD链路品线表 xlsx 路径（重建品牌到期库用） | 1查商品 / 2查借用 |
| `TANGO_OUT_DIR` | 产物（清单/文本/HTML 归属表）输出目录 | 2查借用 / 库存区域 |
| `BI_URL` | BI 系统地址（config.bi.url 未填时读取） | 4查BI |
| `WECOM_GROUP` | 企微默认目标群名 | 杨炒糕 |
| `WECOM_CLI` | wecom-cli 可执行文件绝对路径 | 杨炒糕 |

不设置时，脚本默认读写技能包内的 `output/` 目录；数据表找不到时会提示用参数显式指定路径。

---

## 五、安全边界与使用纪律

- 本包**只做只读查询与本地整理**；不在后台做确认、分配、售后、取消、改价等写操作。
- 账号密码、短信/滑块/扫码验证由你本人完成；技能不代填密码、不读取或转发验证码、不绕过验证。
- 对外联系客户、报价、承诺供货/价格/交期、付款等，须经授权后执行；技能默认不外联、不报价、不承诺。
- `config.json`、`.session.json`、`.bi_state.json`、店铺密码表均为本机私有，勿随包、勿外发。
- 报表为 canvas 渲染，BI 只能截图看数，读不到页面内数字；坐标/行清单随表结构变化需在本机重新量一次。
- `assets/品牌品线到期.json` 随包只带**空占位结构**；内部品牌授权台账不随包分发。接收方用 `build_expiry_asset.py` 按本方自己的品线表 xlsx 重建（见各技能 `data/` 目录说明）。

---

## 六、目录与脚本对照（交付留痕用）

| 技能 | 技能描述（SKILL.md） | 脚本包目录 | 配置模板 | 资产目录 |
|---|---|---|---|---|
| 1查商品 | `1查商品/skills/1查商品/SKILL.md` | `1查商品/scripts/` | `1查商品/config.example.json` | `1查商品/assets/` |
| 2查借用 | `2查借用/skills/2查借用/SKILL.md` | `2查借用/scripts/` | `2查借用/config.example.json` | `2查借用/assets/` |
| 3查纸品 | `3查纸品/skills/3查纸品/SKILL.md`（v1.2.2） | `3查纸品/scripts/` | 无账号配置（数据表外置） | `3查纸品/assets/` |
| 4查BI | `4查BI/skills/4查BI/SKILL.md` | `4查BI/scripts/` | `4查BI/config.example.json` | — |
| 军网京东订单 | `军网京东订单/SKILL.md` | `军网京东订单/scripts/` | `军网京东订单/config/account.example.json` | — |
| 库存区域 | `库存区域/SKILL.md` | `库存区域/scripts/` | 店铺表外置（环境变量/`--xlsx`） | `库存区域/references/` |
| 杨炒糕 | `杨炒糕/SKILL.md` | `杨炒糕/scripts/` | 企微 CLI 授权态 | — |
