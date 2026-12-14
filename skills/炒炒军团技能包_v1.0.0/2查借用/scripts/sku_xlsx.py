# -*- coding: utf-8 -*-
"""SKU归属查询 → 加库存_SKU清单.xlsx（与截图同一次查询、同一份数据）
用法: python sku_xlsx.py <SKU1> <SKU2> ...
输出: <out_dir>/加库存_SKU清单_<n>个_<YYYYMMDD_HHMMSS>.xlsx
  Sheet1 : SKU | 数量 | 店铺 | 已借用/无借用      （数量留空，由用户填写）
  明细   : SKU | 店铺 | SKU主人 | 所属SI | 挂网价 | 已借用/无借用 | 分类
样式固定：深蓝表头(1A3A78)白字加粗 + 细边框；整行底色按分类：
  红 FFE3E3 = 归属他人无借用   黄 FFF6E5 = 无正式报备-仅本人借用
  绿 E2F3E9 = 归属他人本人已借用 / 归属本人   灰 F2F2F2 = 无记录
"""
import os
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side
from sku_query import judge, MY_NAME
from gct_common import get_session

HEAD = "FF1A3A78"
FILL = {"red": "FFFFE3E3", "yellow": "FFFFF6E5", "green": "FFE2F3E9", "gray": "FFF2F2F2"}
SHEETS = [("Sheet1", ["sku", "qty", "shop", "borrow"]), ("明细", ["sku", "shop", "rate", "line", "expire", "owner", "si", "price", "borrow", "cat"])]


def classify(r):
    if r["tone"] == "gray":
        return "⚪无记录", "gray"
    if r["status"] == "归我·直接用":
        return "🟢归属本人", "green"
    if r.get("ok"):
        return "🟢归属他人·本人借用有效", "green"
    if r.get("doing"):
        return "🟡归属他人·本人借用审批中", "yellow"
    return "🚨归属他人无借用", "red"


def build(skus, res, out_dir=None):
    out_dir = out_dir or (mlga_data.out_dir("2查借用") if mlga_data else r"D:\MLGA")
    thin = Side(style="thin", color="FF000000")
    bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    wb = openpyxl.Workbook()
    rows = []
    for s, r in zip(skus, res):
        cat, tone = classify(r)
        price = r["price"]
        rows.append({"sku": s, "qty": None, "shop": r["shop"] or "—", "rate": r.get("rate") or "—", "line": r.get("line") or "—",
                     "expire": (r.get("expire") or "—") + (f" {r['expire_warn']}" if r.get("expire_warn") and r["expire_warn"] not in (r.get("expire") or "") else ""),
                     "owner": r["owner"] or "—", "si": r["si"] or "—",
                     "price": f"{float(price):.2f}" if price not in (None, "", "—") else "—",
                     "borrow": ("借用有效" if r.get("ok") else ("借用审批中" if r.get("doing") else "无借用")), "cat": cat, "tone": tone})
    from sku_table import sort_key  # 与归属明细表同一套排序规则：按店铺顺序，同店铺可用优先
    rows.sort(key=sort_key)
    ws0 = wb.active
    ws0.title = "Sheet1"
    ws1 = wb.create_sheet("明细")
    for ws, cols in [(ws0, SHEETS[0][1]), (ws1, SHEETS[1][1])]:
        for j, h in enumerate(["SKU ", "数量", "店铺", "已借用/无借用"] if ws is ws0 else ["SKU", "店铺", "费率", "品线", "品牌到期", "SKU主人", "所属SI", "挂网价", "已借用/无借用", "分类"], 1):
            c = ws.cell(1, j, h)
            c.font = Font(bold=True, color="FFFFFFFF")
            c.fill = PatternFill("solid", start_color=HEAD)
            c.border = bd
        for i, row in enumerate(rows, 2):
            for j, k in enumerate(cols, 1):
                c = ws.cell(i, j, row[k])
                c.font = Font(name="Calibri", size=11)
                c.border = bd
                c.fill = PatternFill("solid", start_color=FILL[row["tone"]])
        for col, w in (("A", 20), ("B", 10), ("C", 20), ("D", 16)) if ws is ws0 else  (("A", 20), ("B", 18), ("C", 10), ("D", 34), ("E", 24), ("F", 12), ("G", 26), ("H", 10), ("I", 16), ("J", 24)):
            ws.column_dimensions[col].width = w
    out = os.path.join(out_dir, f"加库存_SKU清单_{len(skus)}个_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb.save(out)
    return out, rows


if __name__ == "__main__":
    import sys
    skus = [a for a in sys.argv[1:] if a.isdigit()]
    if not skus:
        print(__doc__); sys.exit()
    _, api = get_session("manage")
    res = [judge(api, s) for s in skus]
    out, rows = build(skus, res)
    print("XLSX:", out)
    for r in rows:
        print(f"  {r['sku']} {r['borrow']} {r['shop']} {r['owner']} {r['si']} {r['price']} {r['cat']}")
