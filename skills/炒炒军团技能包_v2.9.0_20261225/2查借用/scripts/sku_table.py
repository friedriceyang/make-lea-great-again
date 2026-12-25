# -*- coding: utf-8 -*-
"""SKU归属查询 → 归属明细表.xlsx（表头与截图一致，去掉「归属业务员」「SI公司」两列）
用法: python sku_table.py <SKU1> <SKU2> ...
输出: <out_dir>/SKU归属明细_<n>个_<YYYYMMDD_HHMMSS>.xlsx

列顺序（对齐 HTML 表头，去掉归属业务员、SI公司；SKU 后插一列空白的「数量」）：
  SKU | 数量 | 状态 | 店铺 | 费率 | 品线 | 商品品牌 | 品牌到期 | 挂网价 | 本人JDJY借用 | 商品
样式对齐 HTML：浅蓝表头 + 细边框；整行底色 绿/黄/灰；状态列文字绿/黄/灰；
品牌到期列在「临期」「已过期」时标红加粗。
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
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

from sku_query import judge, MY_NAME
from gct_common import get_session, SHOP_ORDER

HEAD_BG = "FFEBF0FA"
FONT_COLOR = {"green": "FF009646", "yellow": "FFE6A000", "gray": "FF828282"}
ROW_BG = {"green": "FFE2F3E9", "yellow": "FFFFF4BE", "gray": "FFF3F3F3"}
RED = "FFCD1E1E"
TONE_ORDER = {"green": 0, "yellow": 1, "gray": 2}


def shop_rank(shop):
    """按 SHOP_ORDER（config.shop_priority）给店铺排序，认不出的排最后"""
    s = str(shop or "")
    norm = s.replace("3C数码", "3C").replace(" ", "")
    for i, key in enumerate(SHOP_ORDER):
        k = key.replace(" ", "")
        if k and k in norm:
            return i
    for i, key in enumerate(SHOP_ORDER):  # 退一步：去掉「店」再比
        k = key.replace(" ", "").rstrip("店")
        if k and k in norm:
            return i
    return 99


def sort_key(r):
    return (shop_rank(r["shop"]), TONE_ORDER.get(r["tone"], 3), str(r["sku"]))

COLS = [("SKU", 20, "sku"), ("数量", 8, "qty"), ("状态", 13, "status"), ("店铺", 15, "shop"), ("费率", 22, "rate"),
        ("品线", 28, "line"), ("商品品牌", 16, "brand"), ("品牌到期", 22, "expire"), ("挂网价", 10, "price"),
        ("本人借用单（杨帆发起）", 36, "borrow"), ("商品", 50, "name")]


def build(skus, res, out_dir=None):
    out_dir = out_dir or (mlga_data.out_dir("2查借用") if mlga_data else r"D:\MLGA")
    res = sorted(res, key=sort_key)  # 表格按店铺顺序（config.shop_priority）排，同店铺可用优先
    thin = Side(style="thin", color="FFDCE0E8")
    bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "归属明细"
    for j, (h, w, _) in enumerate(COLS, 1):
        c = ws.cell(1, j, h)
        c.font = Font(name="微软雅黑", size=11, bold=True, color="FF1E1E1E")
        c.fill = PatternFill("solid", start_color=HEAD_BG)
        c.border = bd
        c.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w
    ws.row_dimensions[1].height = 26

    for i, r in enumerate(res, 2):
        tone = r["tone"]
        price = r["price"]
        vals = {
            "sku": r["sku"], "qty": None, "status": r["status"], "shop": r["shop"] or "—",
            "rate": (r["rate"] or "—") + (f"（{r['rate_note']}）" if r.get("rate_note") else ""),
            "line": r["line"] or "—",
            "brand": r["brand"] or "—",
            "expire": (r["expire"] or "—") + (f"（{r['expire_warn']}）"
                                             if r.get("expire_warn") and r["expire_warn"] not in (r.get("expire") or "") else ""),
            "price": f"¥{float(price):.2f}" if price not in (None, "", "—") else "—",
            "borrow": r.get("borrow_all") or r["borrow"], "name": r["name"] or "",
        }
        red_expire = r.get("expire_warn") in ("临期", "已过期", "")
        for j, (h, w, k) in enumerate(COLS, 1):
            c = ws.cell(i, j, vals[k])
            c.border = bd
            c.fill = PatternFill("solid", start_color=ROW_BG[tone])
            c.alignment = Alignment(vertical="center", wrap_text=(k == "name"))
            font_color = "FF1E1E1E"
            bold = False
            if k == "status":
                font_color = FONT_COLOR[tone]
            if k == "expire" and (r.get("expire_warn") in ("临期", "已过期") or "过期" in str(r.get("expire") or "")):
                font_color, bold = RED, True
            c.font = Font(name="微软雅黑", size=10.5, color=font_color, bold=bold)
        ws.row_dimensions[i].height = 30

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{openpyxl.utils.get_column_letter(len(COLS))}{len(res)+1}"
    out = os.path.join(out_dir, f"SKU归属明细_{len(skus)}个_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb.save(out)
    return out


def main(skus, res=None):
    if res is None:
        _, api = get_session("manage")
        res = [judge(api, s) for s in skus]
    return build(skus, res)


if __name__ == "__main__":
    import sys
    skus = [a for a in sys.argv[1:] if a.isdigit()]
    if not skus:
        print(__doc__); sys.exit()
    print("XLSX:", main(skus))
