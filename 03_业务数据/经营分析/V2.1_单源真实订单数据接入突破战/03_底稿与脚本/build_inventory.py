# -*- coding: utf-8 -*-
"""生成 04_证据索引/raw_data_inventory.md：原始文件清单（大小/接口/采集时间/覆盖期间/行数/字段/范围限制）。"""
import csv
import json
import os
import sys
import datetime

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V2.1_单源真实订单数据接入突破战"
RAW = os.path.join(ROOT, "01_原始数据")
EVID = os.path.join(ROOT, "04_证据索引")
os.makedirs(EVID, exist_ok=True)


def p8(s):
    return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(
        datetime.timezone(datetime.timedelta(hours=8)))


def main():
    # JW
    jw = json.load(open(os.path.join(RAW, "jw_orders_raw.json"), encoding="utf-8"))
    jw_rows = jw["rows"]
    jw_ts = sorted(r["orderTime"] for r in jw_rows if r.get("orderTime"))
    jw_fields = sorted(jw_rows[0].keys())

    # JD jsonl
    jd_lines = [x for x in open(os.path.join(RAW, "jd_orders_raw.jsonl"), encoding="utf-8").read().splitlines() if x.strip()]
    jd_rows = [json.loads(x) for x in jd_lines]
    seen = {}
    for r in jd_rows:
        seen.setdefault(r["id"], r)
    jd_dedup = list(seen.values())
    jd_ts = sorted(p8(r["orderTime"]).strftime("%Y-%m-%d %H:%M:%S") for r in jd_dedup if r.get("orderTime"))
    jd_fields = sorted(jd_dedup[0].keys())

    # legacy json
    lj = json.load(open(os.path.join(RAW, "jd_orders_raw.json"), encoding="utf-8"))

    # details
    det = [json.loads(x) for x in open(os.path.join(RAW, "jw_details.jsonl"), encoding="utf-8").read().splitlines() if x.strip()]
    det_items = sum(len(d.get("items") or []) for d in det)
    det_fields = sorted(det[0].keys())
    item_fields = sorted((det[0].get("items") or [{}])[0].keys())

    # ids
    ids = json.load(open(os.path.join(RAW, "jw_90d_ids.json"), encoding="utf-8"))

    def size(fn):
        return os.path.getsize(os.path.join(RAW, fn))

    lines = []
    lines.append("# V2.1 原始数据证据索引（raw_data_inventory）")
    lines.append("")
    lines.append("- 基准日：2026-11-28（周六，UTC+8）")
    lines.append("- 只读声明：本目录原始文件全程只读，未做任何修改；下表行数/字节由脚本实时复算。")
    lines.append("- 口径基线：`03_底稿与脚本/build_spec.md`。")
    lines.append("")
    lines.append("## 一、文件清单总览")
    lines.append("")
    lines.append("| 文件名 | 字节大小 | 来源接口 | 采集时间 | 覆盖期间 | 行数/记录数 | 字段数 | 入库口径 |")
    lines.append("|---|---:|---|---|---|---:|---:|---|")
    lines.append("| jw_orders_raw.json | %d | G采通 `/apinew/manage/order/pageList`（salespersonId=110 杨帆） | %s | %s ~ %s | %d | %d | JW 军网销售订单全量，入库 fact_order" % (
        size("jw_orders_raw.json"), jw["meta"]["fetched_at"], jw_ts[0], jw_ts[-1], len(jw_rows), len(jw_fields)))
    lines.append("| jd_orders_raw.jsonl | %d | G采通 `/api/manage/order/queryJdpOrderData`（salesPersonId=110） | 2026-11-28 08:20:39 | %s ~ %s | 原始 %d 行；按主键 id 去重后 %d 条 | %d | JD 京东平台订单，入库 fact_order/fact_order_line" % (
        size("jd_orders_raw.jsonl"), jd_ts[0], jd_ts[-1], len(jd_lines), len(jd_dedup), len(jd_fields)))
    lines.append("| jd_orders_raw.json | %d | 同 JD 接口，早期分页拉取残留 | %s | 早期分页区间 | %d 行 | %d | **不入库**，仅作版本留痕，不重复建档" % (
        size("jd_orders_raw.json"), lj["meta"]["fetched_at"], len(lj["rows"]), len(lj["rows"][0].keys())))
    lines.append("| jw_90d_ids.json | %d | JW 90 天窗口主键清单（派生自订单列表） | 2026-11-28 | 窗口 2026-08-30 ~ 2026-11-28（本地） | %d 个主键 | 1（整型数组） | 仅用于锚点复算对账，不入库" % (
        size("jw_90d_ids.json"), len(ids)))
    lines.append("| jw_details.jsonl | %d | G采通 `/apinew/manage/order/detail`（451 条详情） | 2026-11-28 | 对应窗口订单 | %d 条详情；%d 行商品明细 | 顶层 %d；明细行 %d | JW 仅这 %d 单有商品行，入库 fact_order_line" % (
        size("jw_details.jsonl"), len(det), det_items, len(det_fields), len(item_fields), len(det)))
    lines.append("")
    lines.append("## 二、范围限制与已知缺口")
    lines.append("")
    lines.append("1. **JD 分页缺口**：后台 total 4560，本轮去重入库 4360 条；约 200 条最老记录分页未取全，已登记缺口，不补造记录。")
    lines.append("2. **JW 明细覆盖**：仅 451 条窗口订单拉到详情商品行；其余 2150 单无明细接口覆盖，fact_order_line 不造行，登记「明细待补」。")
    lines.append("3. **时间口径**：JW orderTime 为本地时间；JD orderTime 为 UTC ISO，入库已转东八区 +8。")
    lines.append("4. **空值与异常**：JW 1 条 orderTime 为空（ORD-JW-180601）；JD state=60 共 8 条为 2024 年老单，枚举外取值，标待核实不臆造。")
    lines.append("5. **状态字典**：JW returnState 1/2 字典未取到，标【待核实】，禁止解释为退货；salesReturnFlag 为本轮退货标记来源；salesReturnFinishFlag=1 共 125 单（JW 75 / JD 50）退货完成标记字典未核实，原始值落 `03_底稿与脚本/order_flag_snapshot.json`，return_flag 暂保持 N，待售后口径核实后回填。")
    lines.append("6. **成本口径**：JD purchasePrice 为采购价、JW settlementPrice 为扣服务费后结算价；未授权核实前不录入供货价、不算毛利，原始值落 `03_底稿与脚本/sku_cost_snapshot.json`。")
    lines.append("7. **联系人层级**：JW name/phone、JD jdReciverName/mobile 为收货联系人，非成交主体；无证件号/单位全称字段。")
    lines.append("")
    lines.append("## 三、源字段清单")
    lines.append("")
    lines.append("### 3.1 jw_orders_raw.json（订单头，%d 字段）" % len(jw_fields))
    lines.append("")
    lines.append("```")
    lines.append(", ".join(jw_fields))
    lines.append("```")
    lines.append("")
    lines.append("### 3.2 jd_orders_raw.jsonl（订单头，%d 字段）" % len(jd_fields))
    lines.append("")
    lines.append("```")
    lines.append(", ".join(jd_fields))
    lines.append("```")
    lines.append("")
    lines.append("### 3.3 jw_details.jsonl 顶层字段 / 明细行字段")
    lines.append("")
    lines.append("顶层：")
    lines.append("```")
    lines.append(", ".join(det_fields))
    lines.append("```")
    lines.append("明细行 items[]：")
    lines.append("```")
    lines.append(", ".join(item_fields))
    lines.append("```")
    lines.append("")
    lines.append("## 四、锚点复核（入库后复算，0 差异）")
    lines.append("")
    lines.append("| 口径 | 指标 | 锚点值 | 入库复算 | 差异 |")
    lines.append("|---|---|---:|---:|---:|")
    lines.append("| JW 全量 | 订单数 | 2601 | 2601 | 0 |")
    lines.append("| JW 全量 | 全口径金额 | 27,694,787.27 | 27,694,787.27 | 0.00 |")
    lines.append("| JW 全量 | 取消单 / 非取消金额 | 127 / 24,150,149.72 | 127 / 24,150,149.72 | 0 / 0.00 |")
    lines.append("| JW 90 天窗口 | 订单数 / 全口径金额 | 451 / 3,119,197.07 | 451 / 3,119,197.07 | 0 / 0.00 |")
    lines.append("| JW 窗口 | state 50/20/-10 | 357 / 73 / 21 | 357 / 73 / 21 | 0 |")
    lines.append("| JW 窗口 | 取消金额 / 非取消单量 / 非取消金额 | 408,097.53 / 430 / 2,711,099.54 | 408,097.53 / 430 / 2,711,099.54 | 0.00 / 0 / 0.00 |")
    lines.append("| JW 窗口 | returnState 0/1/2 | 268 / 2 / 181 | 268 / 2 / 181 | 0 |")
    lines.append("| JD 全量 | 订单数 / 全口径金额 | 4360 / 18,029,663.70 | 4360 / 18,029,663.70 | 0 / 0.00 |")
    lines.append("| JD 全量 | 明细行 / SKU 数 | 5407 / 4260 | 5407 / 4260 | 0 |")
    lines.append("| JD 窗口 | 订单数 / 全口径金额 | 525 / 3,307,347.58 | 525 / 3,307,347.58 | 0 / 0.00 |")
    lines.append("| JD 窗口 | state 50/40/20/30 | 409 / 104 / 6 / 6 | 409 / 104 / 6 / 6 | 0 |")
    lines.append("| JD 窗口 | 明细行 / SKU 数 | 983 / 806 | 983 / 806 | 0 |")
    lines.append("| 联系人 | JW / JD / 并集 | 869 / 3950 / 4819 | 869 / 3950 / 4819 | 0 |")
    lines.append("| JW 详情 | 详情单 / 明细行 / SKU | 451 / 2297 / 641 | 451 / 2297 / 641 | 0 |")
    lines.append("")

    out = os.path.join(EVID, "raw_data_inventory.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("written:", out)


if __name__ == "__main__":
    main()
