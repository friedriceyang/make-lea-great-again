# 销售指挥台的数据与七岗校验

使用看板请前往 [销售指挥台 V9.1](../../../../../lea-command/README.md)。这里的文件供同步、发布和复核程序使用。

| 文件 | 调用方与用途 |
| --- | --- |
| `data/snapshot.json` | 同步服务与七岗联审读取同一份业务快照。变更路径前须同步迁移读取方。 |
| `data/fy.json`、`frontier.json`、`innov.json`、`daily_push.json` | 分别为财年、情报、创新业务和每日推送提供数据。 |
| `src/` 和相邻的 `nightcity_edit/src/` | 发布脚本与证据复验使用模板和地图生成校验页面。 |
| `dist/index.html`、中台根目录的 `index.html` 和 V3.4 报告 | 七岗发布、上屏检查或回滚使用。请勿手工替换为演示页面。 |

## 维护与验收

- [发布流程](../scripts/publish_role.py)先导出数据，再生成校验页并核验内容。在隔离环境运行 [发布回归测试](../scripts/test_role_flow.py)。
- 修改[数据契约](docs/DATA_SCHEMA.md)时，核对来源、覆盖月份、冲销记录和业务主体。未覆盖月份不能填零，未接入的成本、毛利和库存保持空白。
- 真实业务快照及其生成页面只在授权环境使用。对外演示使用 [sample.json](../../../../../lea-command/sample.json)，不得包含客户明细、标讯联系人和电话。

本目录沿用 [MIT 许可](LICENSE)。地图数据来自 Apache ECharts 4.9.0 的 `china.json`（Apache-2.0）。
