#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CSV/XLSX 通用读取、字段探测、金额与日期解析。无 pandas 依赖。

被 kpi_baseline.py 与 cross_check.py 共用。只做读取与解析，不做任何业务判断。
"""
from __future__ import annotations

import csv
import datetime as _dt
import os
import re

# 字段别名表：越靠前优先级越高
FIELD_ALIASES = {
    "customer": ["客户单位名称", "采购单位", "客户名称", "客户", "单位名称", "购买方", "用户单位"],
    "date": ["公告日期", "发布时间", "发布日期", "采购时间", "下单日期", "成交日期", "订单日期", "签约日期", "日期"],
    "amount": ["金额数值与单位", "订单金额", "成交金额", "销售额", "合同额", "金额", "预算", "价格"],
    "category": ["采购品类", "商品品类", "品类", "类别", "产品线"],
    "channel": ["来源渠道", "采购平台", "渠道", "平台"],
    "sku": ["商品名称", "SKU", "型号", "产品名称", "商品"],
    "qty": ["采购数量", "数量", "件数"],
    "orderid": ["订单编号", "订单号", "项目编号", "商机编号", "合同号", "编号"],
    "owner": ["销售人员", "业务员", "负责人", "客户经理", "销售"],
}

FIELD_CN = {
    "customer": "客户", "date": "日期", "amount": "金额", "category": "品类",
    "channel": "渠道", "sku": "商品", "qty": "数量", "orderid": "单号", "owner": "业务员",
}


def read_table(path: str, sheet: str | None = None) -> tuple[list[str], list[dict]]:
    """读 CSV 或 XLSX，返回 (表头, 行字典列表)。"""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xlsm"):
        return _read_xlsx(path, sheet)
    return _read_csv(path)


def _read_csv(path: str) -> tuple[list[str], list[dict]]:
    last = None
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with open(path, "r", encoding=enc, newline="") as f:
                rows = list(csv.reader(f))
            break
        except UnicodeDecodeError as e:  # 换编码再试
            last = e
            continue
    else:
        raise last  # type: ignore[misc]
    if not rows:
        return [], []
    header = [c.strip() for c in rows[0]]
    out = []
    for r in rows[1:]:
        if not any(str(c).strip() for c in r):
            continue
        d = {}
        for i, h in enumerate(header):
            d[h] = r[i].strip() if i < len(r) and r[i] is not None else ""
        out.append(d)
    return header, out


def _read_xlsx(path: str, sheet: str | None) -> tuple[list[str], list[dict]]:
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    try:
        first = next(it)
    except StopIteration:
        return [], []
    header = [str(c).strip() if c is not None else "" for c in first]
    out = []
    for r in it:
        if r is None or not any(c is not None and str(c).strip() for c in r):
            continue
        d = {}
        for i, h in enumerate(header):
            v = r[i] if i < len(r) else None
            d[h] = "" if v is None else (v.isoformat() if isinstance(v, (_dt.date, _dt.datetime)) else str(v).strip())
        out.append(d)
    wb.close()
    return header, out


def detect_columns(header: list[str], overrides: dict[str, str] | None = None) -> dict[str, str | None]:
    """按别名表探测字段→表头映射。overrides: {field: 实际表头}。"""
    mapping: dict[str, str | None] = {}
    used: set[str] = set()
    for f, cols in (overrides or {}).items():
        if cols in header:
            mapping[f] = cols
            used.add(cols)
        else:
            mapping[f] = None
    for field, aliases in FIELD_ALIASES.items():
        if field in mapping and mapping[field]:
            continue
        best, best_score = None, 0
        for h in header:
            if not h or h in used:
                continue
            for idx, a in enumerate(aliases):
                if h == a:
                    score = 1000 - idx
                elif a in h:
                    score = 500 - idx * 10 - len(h)
                else:
                    continue
                if score > best_score:
                    best, best_score = h, score
        mapping[field] = best
        if best:
            used.add(best)
    return mapping


_NUM = re.compile(r"-?\d+(?:\.\d+)?")
_DATE_PATTERNS = [
    re.compile(r"(\d{4})[-/年.](\d{1,2})[-/月.](\d{1,2})"),
    re.compile(r"(\d{4})[-/年.](\d{1,2})(?![\d])"),
    re.compile(r"(\d{4})(\d{2})(\d{2})"),
]


def parse_amount(text: str) -> tuple[float | None, str, bool]:
    """解析金额，返回 (元, 单位, 是否多值)。'预算280.00万元' → (2800000.0,'万元',False)。"""
    if text is None:
        return None, "", False
    s = str(text).replace(",", "").replace("，", "").strip()
    if not s:
        return None, "", False
    nums = _NUM.findall(s)
    if not nums:
        return None, "", False
    try:
        val = float(nums[0])
    except ValueError:
        return None, "", False
    unit = "元"
    tail = s[: s.find(nums[0]) + len(nums[0]) + 3]
    if "亿" in s:
        val *= 100_000_000
        unit = "亿元"
    elif "万" in tail or "万" in s:
        val *= 10_000
        unit = "万元"
    return val, unit, len(nums) > 1


def parse_date(text: str) -> _dt.date | None:
    """解析日期，支持 2026-11-26 / 2026年11月26日 / 20261126 / 仅年月。"""
    if text is None:
        return None
    s = str(text).strip()
    if not s:
        return None
    m = _DATE_PATTERNS[0].search(s)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = _DATE_PATTERNS[1].search(s)
        if m:
            y, mo, d = int(m.group(1)), int(m.group(2)), 1
        else:
            m = _DATE_PATTERNS[2].search(s)
            if not m:
                return None
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        return _dt.date(y, mo, d)
    except ValueError:
        return None


def to_float(text) -> float | None:
    if text is None or str(text).strip() == "":
        return None
    m = _NUM.search(str(text).replace(",", ""))
    return float(m.group()) if m else None
