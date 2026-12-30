#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨表对账：同一主键在两张表里的条数与金额差异，逐键列出。

用于复盘岗的交叉一致性核验（例：商机台账 vs 客户档案、主台账 vs 岗位成品）。
不判断谁对，只暴露差异。

用法：
  python cross_check.py A.xlsx B.xlsx --key 客户名称 --value 金额
  python cross_check.py A.csv B.csv --key-a 采购单位 --key-b 客户单位名称 --value-a 预算 --value-b 金额
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ledger_io import detect_columns, parse_amount, read_table  # noqa: E402


def norm(s: str) -> str:
    return (s or "").replace(" ", "").replace("\u3000", "").replace("（", "(").replace("）", ")").strip()


def load(path, sheet, key_col, val_col, val_kind):
    header, rows = read_table(path, sheet)
    col = detect_columns(header, {"customer": key_col, "amount": val_col})
    key_col = col["customer"] or key_col
    val_col = col["amount"] or val_col
    if not key_col:
        raise SystemExit(f"{os.path.basename(path)}：未能识别主键列，请用 --key/--key-a 指定")
    if key_col not in header:
        raise SystemExit(f"{os.path.basename(path)}：表头无该列 {key_col}；现有列：{header}")
    if val_col and val_col not in header:
        print(f"[警告] {os.path.basename(path)} 无列「{val_col}」，数值按条数计。", file=sys.stderr)
        val_col = None
    if val_kind == "count":
        val_col = None

    agg = defaultdict(lambda: {"n": 0, "sum": 0.0, "parsed": 0})
    for r in rows:
        k = norm(r.get(key_col, ""))
        if not k:
            continue
        a = agg[k]
        a["n"] += 1
        if val_col and val_col in header:
            v, _, _ = parse_amount(r.get(val_col, ""))
            if v is not None:
                a["sum"] += v
                a["parsed"] += 1
    return dict(agg), key_col, val_col


def main():
    p = argparse.ArgumentParser(description="两表按主键对账")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--sheet-a")
    p.add_argument("--sheet-b")
    p.add_argument("--key", default=None)
    p.add_argument("--key-a", default=None)
    p.add_argument("--key-b", default=None)
    p.add_argument("--value", default=None)
    p.add_argument("--value-a", default=None)
    p.add_argument("--value-b", default=None)
    p.add_argument("--value-kind", default="amount", choices=["amount", "count"])
    p.add_argument("--tol", type=float, default=0.01, help="金额容差")
    p.add_argument("--out", default=None, help="差异 CSV 输出")
    args = p.parse_args()

    A, ka, va = load(args.a, args.sheet_a, args.key_a or args.key, args.value_a or args.value, args.value_kind)
    B, kb, vb = load(args.b, args.sheet_b, args.key_b or args.key, args.value_b or args.value, args.value_kind)
    keys = list(dict.fromkeys(list(A.keys()) + list(B.keys())))

    only_a, only_b, diff, same = [], [], [], []
    for k in keys:
        a, b = A.get(k), B.get(k)
        if a and not b:
            only_a.append((k, a["n"], a["sum"]))
        elif b and not a:
            only_b.append((k, b["n"], b["sum"]))
        else:
            d = round(a["sum"] - b["sum"], 2)
            if abs(d) > args.tol:
                diff.append((k, a["n"], a["sum"], b["n"], b["sum"], d))
            else:
                same.append(k)

    tot = lambda D: (sum(v["n"] for v in D.values()), round(sum(v["sum"] for v in D.values()), 2))  # noqa: E731
    ta, tb = tot(A), tot(B)

    print(f"# 跨表对账 · {os.path.basename(args.a)} vs {os.path.basename(args.b)}")
    print()
    print(f"- 主键：A=`{ka}` / B=`{kb}`；数值列：A=`{va or '按条数'}` / B=`{vb or '按条数'}`")
    print(f"- A：{len(A)} 个主键 / {ta[0]} 条 / 合计 {ta[1]:,.2f}")
    print(f"- B：{len(B)} 个主键 / {tb[0]} 条 / 合计 {tb[1]:,.2f}")
    print(f"- 一致 {len(same)} 项；金额差异 {len(diff)} 项；仅A {len(only_a)} 项；仅B {len(only_b)} 项")
    print()
    if diff:
        print("## 金额差异")
        print("| 主键 | A条数 | A金额 | B条数 | B金额 | 差异(A-B) |")
        print("|---|---|---|---|---|---|")
        for k, an, av, bn, bv, d in sorted(diff, key=lambda x: -abs(x[5]))[:20]:
            print(f"| {k[:34]} | {an} | {av:,.2f} | {bn} | {bv:,.2f} | {d:,.2f} |")
        print()
    if only_a:
        print("## 仅存在于 A")
        for k, n, s in only_a[:20]:
            print(f"- {k[:50]}（{n} 条，{s:,.2f}）")
        print()
    if only_b:
        print("## 仅存在于 B")
        for k, n, s in only_b[:20]:
            print(f"- {k[:50]}（{n} 条，{s:,.2f}）")
        print()
    verdict = "一致" if not (diff or only_a or only_b) else "存在差异，需逐项核实原因"
    print(f"**结论**：{verdict}。本工具只暴露差异，不判定哪方正确。")
    if not same:
        print("**提示**：两表主键零交集，优先怀疑命名口径不一致（含地区/括号后缀、全半角、"
              "主体层级不同），建议改用客户编号等稳定键重新对账，再判断是否为实质差异。")

    if args.out:
        with open(args.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["主键", "A条数", "A金额", "B条数", "B金额", "差异(A-B)", "类型"])
            for k, an, av, bn, bv, d in diff:
                w.writerow([k, an, f"{av:.2f}", bn, f"{bv:.2f}", f"{d:.2f}", "金额差异"])
            for k, n, s in only_a:
                w.writerow([k, n, f"{s:.2f}", 0, "0.00", f"{s:.2f}", "仅A"])
            for k, n, s in only_b:
                w.writerow([k, 0, "0.00", n, f"{s:.2f}", f"-{s:.2f}", "仅B"])


if __name__ == "__main__":
    main()
