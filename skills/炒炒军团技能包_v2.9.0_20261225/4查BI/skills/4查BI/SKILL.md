---
name: 4查BI
version: 1.2.0
description: BI数据看板截图与黄框标注（OurwayBI）。当用户说「查询BI最新数据」「导出BI数据」「看BI」「业务员看板」「销售事业部看板」「SPL05」「SA00」，或要求「框选/标注某人某部数据」「把某行圈出来」时使用。框选目标由配置 defaults 或运行时 --preset 指定，不预设任何人/部门。触发词：BI、查询BI、导出BI数据、业务员看板、销售事业部看板、SPL05、SA00、最新数据、框选、标注、圈出来。
icon: 📈
---

# 4查BI：BI 数据看板截图 + 黄框标注

> **🎯 技能效果**：截取 SPL05 业务员数据看板与 SA00 销售事业部看板最新画面，按需用黄框圈出指定业务员整行或某个部门整块，便于汇报时一眼定位目标数据。
>
> **💬 怎么用**：
> - 直接对话：「看 BI 最新数据」「业务员看板（SPL05）」「事业部看板（SA00）」「上月看板」「把某业务员/某部门圈出来」
> - 脚本：`bi_dashboards.py`（默认截 SPL05 + SA00 当月，`--which spl05/sa00` 单选，`--prev` 加上月）；`annotate_bi.py` 手动补框
> - 框选目标由 `config/annotate_presets.json` 的 `defaults` 或运行时 `--preset 看板:目标` 指定，不预设任何人/部门
>
> **📦 产出**：黄框标注版 PNG（`_标注.png`）交付；原图留同目录备查。报表为 canvas 渲染，只能截图看数，读不到页面内数字。

## 脚本
```
python <SCRIPTS>\bi_dashboards.py                 # 默认两张：SPL05 + SA00(当月)
python <SCRIPTS>\bi_dashboards.py --which spl05     # 只截业务员看板
python <SCRIPTS>\bi_dashboards.py --which sa00      # 只截事业部当月
python <SCRIPTS>\bi_dashboards.py --prev            # 额外截 SA00(上月)
```

## 两个固定搜索词（必须记住）
| 搜索词 | 报表菜单名 | 看板 |
|---|---|---|
| **SPL05** | SPL05-业务员维度（BPG委托订单） | 业务员数据看板（二三级组织 → 业务员 → 是否做BD业务 → 1~25号日列 + 总计） |
| **00** | SA00-(当月)平台销售管理中台看板 | 整个销售事业部数据看板（默认当月） |

用户说「查询 BI 最新数据 / 导出 BI 数据」= 两张都要；「业务员看板」= SPL05；「事业部看板」= 00；「上月看板」= 加 `--prev`。

## 黄框标注（目标由配置指定，不预设）

跑 `bi_dashboards.py` 时按 `config\annotate_presets.json → defaults` 自动加框；**defaults 为空数组则不框选任何人/部门**。

| 看板 | 框选目标来源 |
|---|---|
| SA00（销售事业部看板） | defaults.sa00 填业务员姓名，框「销售员达成表」该业务员整行 |
| SPL05（业务员数据看板） | defaults.spl05 填部门名，框该二三级组织整块（含该组总计行） |

- 脚本 stdout 会打印两行：`截图: xxx.png` 和 `标注: xxx_标注.png`（无框选目标时只出原图）。
- **交付标注版**（`_标注.png`）；原图留在同目录备查，用户要原图再给。
- 改默认目标只改 `defaults` 里的名字；要框新的组，先在 `spl05.blocks` 里量一个坐标。

手动补框 / 框别的对象：

```
python <SCRIPTS>\annotate_bi.py <截图路径> --preset sa00:业务员姓名
python <SCRIPTS>\annotate_bi.py <截图路径> --preset spl05:部门名
python <SCRIPTS>\annotate_bi.py <截图路径> --preset sa00:张三 --preset sa00:李四      # 多个
python <SCRIPTS>\annotate_bi.py <截图路径> --box 20,746,1912,878 [--label 文字]        # 手动坐标
```

- `sa00:<姓名>`：框「销售员达成表」里该业务员整行（姓名清单在预设 `sa00.rows` 里，按本机截图顺序维护）。
- `spl05:<组名>`：框该二三级组织整块（含该组总计行）。
- 坐标存在 `config\annotate_presets.json`；**表结构变动（新增业务员、增删分组、行高变化）后必须重新量一次并更新该文件**，否则框会偏（脚本只会打印“标注跳过”，不会报错中断出图）。
- 默认不写字（避免压住数据）；要加文字用 `--label`。
- 依赖 `pillow`（本机已装）。

## 执行流程
1. 运行脚本（约 1.5 分钟，含两次 15 秒报表渲染等待）；脚本会自动带黄框生成 `_标注.png`
2. 读 stdout 的「标注: 路径」，把**标注版** PNG 发给用户（用 RichMediaCard，不要只贴路径）
3. 用 1-2 句话说明截图时间：文件名带日期时间，报表左上角有「筛选时间」「最近更新时间」
4. stdout 若出现「标注跳过（坐标预设不匹配）」，说明表结构变了：交付原图并把截图发给用户，同时提示需要补坐标

## 输出
- `<本包目录>\output\BI_业务员数据看板_<yyyyMMdd_HHmm>.png`（约 1920×1900）
- `<本包目录>\output\BI_销售事业部看板(当月)_<yyyyMMdd_HHmm>.png`（约 1920×1550）

## 登录态
- `.bi_state.json`（Playwright storage_state）在技能根目录，通常数天有效
- 失效时脚本自动用 `config.json → bi.user/pwd` 重登并刷新 `.bi_state.json`
- 报表是 canvas 渲染，**不能用 DOM 读数字**；用户要具体数值时让他看截图

## 注意
- 「00」还会搜出 SA00-(上月)，只在要上月数据时用 `--prev`
- 依赖：`pip install playwright` + `python -m playwright install chromium`（本机已装，chromium 1255）
- 报表默认筛选「当月」，其他月份需在 BI 里手动切换
- 登录失败先查 `config.json → bi` 的 url / user / pwd

