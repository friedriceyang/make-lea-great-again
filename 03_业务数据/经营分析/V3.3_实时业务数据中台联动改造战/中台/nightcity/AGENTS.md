# AGENTS.md — 给智能体的说明

你拿到的是一套已完成的数据看板。**默认动作是：换数据、重新构建，不要重写页面。**

## 常规任务流程
1. 读 `docs/DATA_SCHEMA.md`，把用户的数据整理成 `snapshot.json` + `fy.json`（字段名不可改）
2. `python3 build.py --snap … --fy …` → 产出 `dist/index.html`
3. 用 Playwright/Chromium 打开 `dist/index.html`，逐个点开 10 个标签 + 点一个月份节点 + 点一个省份，确认 **无 console 报错、无横向滚动**（桌面 1440 与手机 390 各一次）
4. 把 `dist/index.html` 交给用户

## 改页面
- 所有页面是 `src/template.html` 里 `P.xxx = () => ({h: 'HTML字符串', i: 初始化函数?})`；标签在 `TABS` 数组。新增页面 = 加一个 `P.key` + 在 `TABS` 里登记一项。
- 可复用组件：`panel() kpi() hbars() vbars() donut() table()`；配色变量在 `:root`（--y 黄 --c 青 --m 品红 --p 紫）。
- 首页 `P.ov` 由原"财年画像"与"总览"合并而成（晶体 `initStage()`、地图 `renderMap()`、月份弹窗 `openM()`）。
- 单文件、不引外部 JS 库；唯一外链是 Google Fonts（被屏蔽时自动回退系统字体）。

## 不可违反的约束
- 不编造数据：无数据的月份显示"无/未覆盖"，**不填 0**；成本/毛利/库存保持空态
- 红冲（负数）单独列示，不计入正向业绩
- 两个来源口径不同的数据（fy.json 明细 vs snapshot 月度）不得直接相加或做环比，页面已有口径提示，保留它
- 动效（脉冲、滚动）只是演示，不得改动或伪造指标
- 不展示标讯联系人/电话；公开分享前必须跑 `tools/anonymize.py`
- 修改后必须重新做第 3 步的检查
