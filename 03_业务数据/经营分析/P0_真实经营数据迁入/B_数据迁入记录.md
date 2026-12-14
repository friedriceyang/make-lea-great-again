# B_数据迁入记录（P0 真实经营数据迁入）

- 迁入日期：2026-11-28；迁入执行：05杨炒锅·数据台账专员；校验：06杨炒勺·销售复盘专员
- 迁入版本独立另存于 `01_迁入数据表\`；原始台账只读未改。
- 编码规则：CSV 全部 UTF-8 BOM，列数与基线表头逐列校验；空表保留表头与基线字段。

## 一、来源文件与迁入对照

| # | 来源文件（只读） | 工作表/记录 | 目标基线表 | 迁入行数 | 校验结果 |
|---|---|---|---|---:|---|
| 1 | `04_主台账\台账汇总_20261127.xlsx` | 客户主档案 2 行 | dim_customer | 2 | 主键唯一、必填齐、外键自洽 |
| 2 | 同上 | 商机主台账 28 行 | fact_opportunity | 28 | 主键唯一；26 行未建档线索 cust_id 留空（QC-CON-04 留痕） |
| 3 | 同上 | 跟进任务台账 12 行 | fact_follow_task | 12 | 主键唯一；OP/CUST 引用全部可回溯 |
| 4 | 同上 | 数据质量与风险台账 18 行 | fact_data_quality | 18 | 既有 ISS-001~018 沿用；本轮新检 56 条追加为 ISS-019~074 |
| 5 | 同上 | 历史采购明细表 27 行 | fact_hist_purchase | 27 | 外键 cust_id 全部命中；多口径分列；不计销售额 |
| 6 | 同上 | 商机关联索引 2 行 | （关联核对依据，未直入库） | 0 | 与客户/商机关联交叉核对一致 |
| 7 | `商机台账_广东_20261127.xlsx` sheet「商机台账」 | 32 行（T01 提取稿） | ODS 留档，未入 fact_opportunity | 0 | 无 OP 主键；待补主键并出对照清单后迁入（QC-CON-13） |
| 8 | `02_子AgentB_客户档案\客户档案.csv / 历史采购明细表.csv / 跟进任务台账.csv` | 2 / 27 / 12 行 | 与主台账同源交叉核对 | 0（不重复入库） | 内容与主台账一致，去重键复核通过 |
| 9 | S1 京东后台 / S2 军网 / S3 G采通 / S5 BI | 未授权 | fact_order / fact_order_line / fact_sales_perf / dim_sku | 0（空表） | 待授权接入后按 H 模板导入 |
| 10 | 04 供货核验稿候选 SKU | 23+5 行（G 类核验素材） | dim_sku | 0（空表） | 候选 SKU 属核验/报价素材，非成交 SKU；在售状态与主数据待核后建档 |

## 二、迁入后各表行数

| 基线表 | 物理表名 | 行数 | 说明 |
|---|---|---:|---|
| TBL-CUST | dim_customer | 2 | 建档客户 2 家（B 类公开档案，非成交客户） |
| TBL-ORD | fact_order | 0 | 空表；未授权取数 |
| TBL-ORDL | fact_order_line | 0 | 空表；未授权取数 |
| TBL-SKU | dim_sku | 0 | 空表；SKU 主数据待接入 |
| TBL-PERF | fact_sales_perf | 0 | 空表；BI/订单汇总未接入 |
| TBL-OPP | fact_opportunity | 28 | C 类公开商机 |
| TBL-TASK | fact_follow_task | 12 | E 类内部跟进任务 |
| TBL-ALERT | fact_alert | 0 | 本轮无触发登记 |
| TBL-DQ | fact_data_quality | 74 | 既有 18 + 本轮新检 56 |
| TBL-HIST | fact_hist_purchase | 27 | D 类公开历史，非订单表 |

## 三、校验记录

- 主键唯一性：dim_customer / fact_opportunity / fact_follow_task / fact_hist_purchase / fact_data_quality 主键无重号断号（QC-UNI-01/07/09/11/12 通过）。
- 外键一致性：任务→商机、任务→客户、历史→客户引用全部命中父表；商机未建档 26 行 cust_id 留空，未伪造关联。
- 金额校验：可解析金额非负、无数值列混入单位字符串；框架单价/下浮率未折算合同额；历史表金额未进入订单表（QC-VAL-16 通过）。
- 编码与列数：10 张 CSV 均 UTF-8 BOM，表头与 schema_def.py 基线字段逐列一致，无坏行。
- 未闭环事项与逐条样例见 `F_异常数据清单.csv`；字段级映射见 `D_数据字段映射表.csv`。
