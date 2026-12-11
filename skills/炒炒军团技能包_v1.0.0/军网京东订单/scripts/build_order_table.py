#!/usr/bin/env python3
"""
把从 G采通后台采集到的订单 JSON 整理为按服务商账号排序的 CSV 和纯文本表。

纯本地后处理：不依赖浏览器会话，不发起网络请求。采集（登录、分页拉单、读分配记录）
在浏览器上下文完成后，把结果存成 JSON 交给本脚本。

输入 JSON 格式（两种均可）：
  1. 订单对象数组；
  2. {"orders": [ ... ]}。

每条订单支持的字段（别名兼容，缺省填空/-）：
  项目名称   projectName / project
  对接平台   targetPlatformName / platformName / platform / shopName
  订单编号   targetOrderCode / orderCode / jdOrderId
  订单金额   orderPrice / price
  业务员     salespersonName / salesperson / salesPersonName / sales
  服务商账号 serviceProviderName / serviceAccount / buyerName / serverCompanyName / serverName
  下单时间   orderTime / time（可选，存在时自动成列）
  来源       src / source（可选，存在时自动成列，如 JW军网 / JD京东）

用法：
  python build_order_table.py orders.json
  python build_order_table.py orders.json --csv 订单.csv --txt 订单.txt
"""

import argparse
import csv
import json
import sys

BASE_COLUMNS = ["项目名称", "对接平台", "订单编号", "订单金额", "业务员", "服务商账号"]

FIELD_ALIASES = {
    "项目名称": ["projectName", "project"],
    "对接平台": ["targetPlatformName", "platformName", "platform", "shopName"],
    "订单编号": ["targetOrderCode", "orderCode", "jdOrderId"],
    "订单金额": ["orderPrice", "price"],
    "业务员": ["salespersonName", "salesperson", "salesPersonName", "sales"],
    "服务商账号": ["serviceProviderName", "serviceAccount", "buyerName", "serverCompanyName", "serverName"],
    "下单时间": ["orderTime", "time"],
    "来源": ["src", "source"],
}

# 可选列：仅当至少一条订单有非空值时才纳入表头
OPTIONAL_COLUMNS = ["来源", "下单时间"]


def pick(order, column):
    for key in FIELD_ALIASES[column]:
        if order.get(key) not in (None, ""):
            return str(order[key]).strip()
    return ""


def normalize(order):
    row = {col: pick(order, col) for col in BASE_COLUMNS}
    for col in OPTIONAL_COLUMNS:
        row[col] = pick(order, col)
    # 对接平台 / 服务商账号为空时统一显示 -
    for col in ("对接平台", "服务商账号"):
        if row[col] == "":
            row[col] = "-"
    return row


def active_columns(rows):
    cols = list(BASE_COLUMNS)
    for col in OPTIONAL_COLUMNS:
        if any(r[col] for r in rows):
            cols.append(col)
    return cols


def sort_key(row):
    account = row["服务商账号"]
    # 空服务商（-）排最后，其余按账号名升序
    return (1, "") if account == "-" else (0, account)


def render_text(rows, columns):
    widths = {col: len(col) for col in columns}
    for row in rows:
        for col in columns:
            widths[col] = max(widths[col], len(row[col]))

    def fmt(row):
        return " | ".join(row[col].ljust(widths[col]) for col in columns)

    line = "-+-".join("-" * widths[col] for col in columns)
    lines = [fmt({col: col for col in columns}), line]
    lines.extend(fmt(row) for row in rows)
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="G采通销售订单结果整理")
    ap.add_argument("input", help="订单 JSON 文件路径")
    ap.add_argument("--csv", help="输出 CSV 路径")
    ap.add_argument("--txt", help="输出纯文本表路径")
    args = ap.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    orders = data["orders"] if isinstance(data, dict) and "orders" in data else data
    if not isinstance(orders, list):
        sys.exit("输入 JSON 必须是数组或含 orders 数组的对象")

    rows = sorted((normalize(o) for o in orders), key=sort_key)
    columns = active_columns(rows)

    if args.csv:
        with open(args.csv, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)

    text = render_text(rows, columns)
    if args.txt:
        with open(args.txt, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)

    print(f"\n共 {len(rows)} 笔订单。", file=sys.stderr)


if __name__ == "__main__":
    main()
