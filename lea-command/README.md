# 炒炒军团 · 销售指挥台 V7

**直接体验**　下载 [index.html](index.html)，用浏览器打开即可。这个文件包含完整的前端源码、地图和演示数据，无需服务器。GitHub 文件页可用 “Download raw file” 下载。

**换成自己的数据**　点右上角「数据源」，选择 Night City 的 `data/snapshot.json`。可先用 [sample.json](sample.json) 试跑。快照在浏览器本地解析，切换或刷新前请导出跟进记录。内置演示、手动导入和命令行输出均独立于个人云端同步、定时任务和推送服务。

## 给智能体使用

将本目录整体复制到工作区，先读 [SKILL.md](SKILL.md)。命令使用 Node.js 18+，无需安装依赖。在本目录运行以下命令。

```sh
node agent.mjs summary sample.json
node agent.mjs brief sample.json
node agent.mjs html sample.json example.html
node --test test.mjs
```

| 命令 | 结果 |
| --- | --- |
| `summary` | 单行 JSON。示例有 2 条公告，1 条在窗，1 条 48 小时内截止，1 条唯一匹配。 |
| `brief` | Markdown 晨报，含今日优先、客户回访、市场机会、情报与七岗回填。 |
| `html` | 写入新的单文件看板，打开即显示所选快照。已有文件不会被覆盖。 |

也可直接从 [logic.mjs](logic.mjs) 导入 `analyze(snapshot)`，返回 `{summary, brief}`。程序按快照时间（北京时间）回放。标题、截止时间原文和预算同时相同且双方唯一才关联客户。统计时排除过期和截止时间不明确的公告。

## 数据与页面

兼容本仓库 `03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台/nightcity/data/snapshot.json`。输入使用 UTF-8 JSON，最大 15 MB。字段示例见 [sample.json](sample.json)。

| 字段 | 用途 |
| --- | --- |
| `gen`、`feed`、`inq_match_groups` | 时间、标讯和客户匹配，驱动商机雷达及晨报 |
| `cust`、`backend.monthly`、可选 `v37m` | 客户档案、订单、财年晶体与经营分析，金额单位为元 |
| `task_board` | 七岗协同与回填记录 |
| `frontier`、`innov.items`、`daily_push.items` | 情报站、开源项目和课程 |
| `cat_stats`、`opp_list` | 品类与商机 |

总览还提供省份双指标地图、蓝海雷达、知识星图和 CEO 晨报。查看七岗协同可打开原项目的 16 个技能入口。点击外部资料链接时需要联网。

**数据保护**　公开分发原版文件即可。生成的 HTML 内嵌完整快照，晨报也可能含客户信息。请把真实输出保存到仓库外的受控目录。仅使用有权读取且可信的快照。
