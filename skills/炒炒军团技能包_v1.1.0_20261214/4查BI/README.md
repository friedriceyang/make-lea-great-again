# 4查BI v1.2.0 —— BI 数据看板截图 + 黄框标注

> 说「查询 BI 最新数据」→ 两张看板截图：SPL05 业务员维度 + SA00 当月事业部
> **框选目标不预设任何人/部门**：`annotate_presets.json → defaults` 留空时不自动框选；需要框谁在配置里填目标，或运行时用 `--preset` 指定，输出 `_标注.png`（原图同目录保留）

## 安装（2 步）
1. `pip install playwright` 然后 `python -m playwright install chromium`
2. `python install.py`（自动装到 Doubao / DoubaoWork 的技能目录；也可 `python install.py <目录>`）
   装完重启客户端。

## 首次使用要配账号
把 `config.example.json` 复制为 `config.json`，填 `bi.url / bi.user / bi.pwd`。
脚本先试 `.bi_state.json` 登录态，失效会自动用账号重登并刷新登录态。

## 怎么用
- 「查询 BI 最新数据 / 导出 BI 数据」→ 两张
- 「业务员看板」→ 只 SPL05
- 「事业部看板」→ 只 SA00 当月
- 「上月看板」→ 加 `--prev`

## 黄框标注（默认自动）
`bi_dashboards.py` 截完图按 `config\annotate_presets.json → defaults` 自动加框；**defaults 为空则不框选任何人/部门**。要自动框选时在配置里填目标（如 `sa00:["张三"]`），多出一份 `_标注.png`。

手动补框：
```
python scripts\annotate_bi.py <图> --preset sa00:业务员姓名
python scripts\annotate_bi.py <图> --preset spl05:部门名
python scripts\annotate_bi.py <图> --box 20,746,1912,878 --label 文字   # 手动坐标
```
- 坐标在 `config\annotate_presets.json`，**表结构或行数变了要重新量**
- 依赖 `pip install pillow`

## 输出
`<本包目录>\output\BI_<看板名>_<yyyyMMdd_HHmm>.png`

## 两个固定搜索词
| 搜索词 | 报表 |
|---|---|
| SPL05 | SPL05-业务员维度（BPG委托订单） |
| 00 | SA00-(当月)平台销售管理中台看板 |

## 说明
- 报表是 canvas 渲染，读不到 DOM 数值，只能截图看数
- 分包不含 `config.json`、`.bi_state.json`（账号与登录态不随包分发），首次使用时按上面「首次使用要配账号」配置
