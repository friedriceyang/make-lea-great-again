# NIGHT CITY · 数据中台

赛博朋克风的 B 端经营数据看板。**单文件 HTML、零依赖、无需服务器**，双击 `dist/index.html` 即可打开。

首页（经营总览）= **财年能量晶体** + **客户省份地图** + 经营指标；另有 9 个页面：业绩视图、客户视图、投标项目、商机视图、Agent 监控、风险与决策、商品情报、主营分析、标讯匹配。

- 能量晶体：随财年（4月→次年3月）累计业绩成长；12 条月份线，线越粗该月业绩越好；线上周期性出现心电图脉冲注入晶体；点月份弹出月度经营舱（汇总、环比、新增/流失客户、产品结构、客户贡献）。
- 中国地图：按客户所在省份的业绩分 5 档着色，可切换月份，点省份看省内客户。

## 快速开始
```bash
python3 build.py            # 用 data/ 里的演示数据生成 dist/index.html
open dist/index.html        # 或直接双击
```
`data/` 里是**脱敏演示数据**（客户名已替换、金额已扰动），不是真实业务数据。

## 接你自己的数据
1. 按 [docs/DATA_SCHEMA.md](docs/DATA_SCHEMA.md) 生成 `snapshot.json` 和 `fy.json`
2. `python3 build.py --snap 你的snapshot.json --fy 你的fy.json`
3. 要公开分享：先 `python3 tools/anonymize.py --snap … --fy … --out data/` 脱敏

## 目录
```
src/template.html      页面本体（HTML+CSS+JS，占位符 __D__ __FY__ __MAP__）
src/china-map.json     预投影的省份 SVG 路径（34 省）
data/                  演示数据
tools/anonymize.py     脱敏工具
build.py               注入数据 → 单文件
docs/DATA_SCHEMA.md    数据契约
AGENTS.md              给其他 AI 智能体的使用与改造说明
```

## 数据口径（必须保留）
历史累计快照，非实时订单；动效仅为演示，不改动任何数值；成本/毛利/库存未接入保持空态；红冲单独统计；未覆盖月份不按 0 计；不展示标讯联系人和电话。

## License
MIT。地图数据源自 Apache ECharts 4.9.0 `china.json`（Apache-2.0）。
