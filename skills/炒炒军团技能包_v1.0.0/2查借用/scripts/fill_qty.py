# -*- coding: utf-8 -*-
"""按「编码→数量」回填数量列（配合批量清单场景）
用法:
  python fill_qty.py "<清单.xlsx>"                        # 回填该清单同目录/默认输出目录下最新的两个 xlsx
  python fill_qty.py "<清单.xlsx>" "<加库存清单.xlsx>" "<归属明细.xlsx>"

清单要求：有一列是 12 位编码，另一列是数量；表头含「编码」「数量」关键字即可，按列名自动识别，
识别不到就退化为「第1列=编码、第2列=数量」。
只写「数量」列，不动样式、不动行序、不动其它列。
"""
import os, re, sys, glob
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment

OUT_DIR = os.environ.get("MLGA_OUT") or (mlga_data.out_dir("2查借用") if mlga_data else r"D:\MLGA")
CODE_RE = re.compile(r"^\d{12}$")


def load_qty(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return {}
    head = [("" if c is None else str(c)).strip() for c in rows[0]]
    ci = qj = None
    for i, h in enumerate(head):
        if h in ("编码", "SKU", "sku编码", "商品编码") and ci is None:
            ci = i
        if h in ("数量", "采购数量", "下单数量") and qj is None:
            qj = i
    if ci is None:
        ci = 0
    if qj is None:
        qj = 1 if len(head) > 1 else 0
    qty = {}
    for r in rows[1:]:
        if ci >= len(r):
            continue
        code = str(r[ci] if r[ci] is not None else "").strip().split(".")[0]
        if not CODE_RE.match(code):
            continue
        v = r[qj] if qj < len(r) else None
        if v is None or str(v).strip() == "":
            continue
        m = re.search(r"\d+(\.\d+)?", str(v))
        if not m:
            continue
        qty[code] = int(float(m.group(0)))
    return qty


def fill(path, qty):
    wb = openpyxl.load_workbook(path)
    filled = 0
    for ws in wb.worksheets:
        if ws.max_column < 2:
            continue
        if str(ws.cell(1, 2).value or "").strip() != "数量":
            continue
        for i in range(2, ws.max_row + 1):
            code = str(ws.cell(i, 1).value or "").strip().split(".")[0]
            if code in qty:
                c = ws.cell(i, 2, qty[code])
                c.font = Font(name="微软雅黑", size=10.5)
                c.alignment = Alignment(horizontal="center", vertical="center")
                filled += 1
    wb.save(path)
    return filled


def latest(pattern):
    files = sorted(glob.glob(os.path.join(OUT_DIR, pattern)), key=os.path.getmtime)
    return files[-1] if files else None


def main(argv):
    if not argv:
        print(__doc__)
        return
    src = argv[0]
    qty = load_qty(src)
    print(f"清单 {os.path.basename(src)} → {len(qty)} 个编码带数量")
    targets = list(argv[1:])
    if not targets:
        for pat in ("加库存_SKU清单_*.xlsx", "SKU归属明细_*.xlsx"):
            t = latest(pat)
            if t:
                targets.append(t)
    for p in targets:
        n = fill(p, qty)
        print(f"回填 {n} 行 → {p}")


if __name__ == "__main__":
    main(sys.argv[1:])
