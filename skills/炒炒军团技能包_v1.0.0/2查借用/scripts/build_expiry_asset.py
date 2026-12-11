# -*- coding: utf-8 -*-
r"""重建 assets/品牌品线到期.json（来源：JD链路品线表 xlsx）

用法:
    python build_expiry_asset.py "JD链路品线表.xlsx"
    # 路径优先级：命令行参数 > 环境变量 TANGO_CATEGORY_XLSX > 报错提示指定；只写当前技能包自己的 assets/
口径:
    - 只保留 状态 = 已生效 / 即将到期 的行，资质过期、无效的行丢弃
    - 到期日取该键下最早的一天
"""
import json, os, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_ROOT = os.path.dirname(HERE)
OUT = os.path.join(PKG_ROOT, "assets", "品牌品线到期.json")
DEFAULT_SRC = os.environ.get("TANGO_CATEGORY_XLSX", "")
VALID = ("已生效", "即将到期")


def build(src):
    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    exact, shop_brand, stat = {}, {}, {"rows": 0, "skip": 0}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[0] or not r[8]:
            continue
        shop, brand = str(r[0]).strip(), str(r[8]).strip()
        cat1, cat2, cat3 = (str(r[11] or "").strip(), str(r[14] or "").strip(), str(r[16] or "").strip())
        exp = r[21]
        exp = exp.strftime("%Y-%m-%d") if hasattr(exp, "strftime") else str(exp or "").split(" ")[0]
        if not exp or exp == "None" or str(r[23] or "").strip() not in VALID:
            stat["skip"] += 1
            continue
        stat["rows"] += 1
        k = "|".join([shop, brand, cat1, cat2, cat3])
        cur = exact.get(k)
        if cur is None or exp < cur["e"]:
            exact[k] = {"e": exp, "l": str(r[18] or ""), "g": str(r[10] or "")}
        line = "-".join(x for x in (cat1, cat2, cat3) if x)
        sb = shop_brand.setdefault(f"{shop}|{brand}", [])
        if [line, exp] not in sb:
            sb.append([line, exp])
    asset = {"source": os.path.basename(src), "built": __import__("datetime").date.today().isoformat(),
             "exact": exact, "shop_brand": shop_brand}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(asset, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{OUT}  {os.path.getsize(OUT)/1024/1024:.2f}MB  行{stat['rows']} 跳过{stat['skip']} "
          f"精确键{len(exact)} 店铺品牌键{len(shop_brand)}")


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SRC
    if not src or not os.path.exists(src):
        raise SystemExit("请用参数，或设置环境变量 TANGO_CATEGORY_XLSX，指定 JD链路品线表 xlsx 的路径")
    build(src)
