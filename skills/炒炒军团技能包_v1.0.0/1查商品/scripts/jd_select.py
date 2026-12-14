# -*- coding: utf-8 -*-
"""技能2：京东商品库选品（通用版，带商品缩略图）
用法:
  python jd_select.py --kw 汽油鼓风机 --max-price 460 --top 6
  python jd_select.py --kw 复印纸 --must "A4" "70g" --exclude 彩色 B5 --max-price 100
  python jd_select.py --sku 100224891923
参数:
  --kw        搜索关键词（可多个，空格分开；脚本会自动翻 2 页）
  --must      商品名必须包含的正则（可多个）
  --exclude   商品名包含任一则排除（可多个）
  --max-price 预算上限（含）
  --min-price 价格下限
  --top       最多返回几个（默认 6）
  --sku       直接按 SKU 查
  --sort      near(默认，价格贴近预算优先) | cheap(便宜优先) | exp(贵的优先)
输出: output/京东选品_<kw>_<时间>.png（含商品缩略图） + JSON 行
"""
import os, sys, json, re
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime
from io import BytesIO

import requests
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gct_common import get_session, CFG, PKG_ROOT, query_report
from expiry import lookup as expiry_lookup, line_text, expire_text
from rate import rate_text as rate_lookup

OUT_DIR = CFG.get("out_dir") or (mlga_data.out_dir("1查商品") if mlga_data else os.path.join(PKG_ROOT, "output"))
FONT = CFG.get("font_path", "C:/Windows/Fonts/msyh.ttc")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")

HEAD_BG = (235, 240, 250)
GRID = (200, 205, 215)
DRow = (255, 255, 255)


def _font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def _price(x):
    try:
        return float(x)
    except Exception:
        return None


def search(api, name, page=1, size=60):
    j = api("/apinew/jd/item/getPage", {"pageNo": page, "pageSize": size, "name": name})
    return (j.get("result") or {}).get("list") or []


def select(kws, must=(), exclude=(), max_price=None, min_price=None, top=6, sort="near", pages=2, dedupe=True,
           min_shelf=None):
    sess, api = get_session("customer")
    seen, pool = set(), []
    for kw in kws:
        for pg in range(1, pages + 1):
            for it in search(api, kw, pg):
                if it["wareId"] not in seen:
                    seen.add(it["wareId"]); pool.append(it)
    out = []
    for it in pool:
        n = it.get("name") or ""
        if any(not re.search(m, n, re.I) for m in must): continue
        if any(re.search(e, n, re.I) for e in exclude): continue
        pr = _price(it.get("memberPrice"))
        if pr is None or pr <= 0: continue
        if max_price is not None and pr > max_price: continue
        if min_price is not None and pr < min_price: continue
        shelf = it.get("shelfDuration")
        try:
            shelf = int(shelf) if shelf is not None else None
        except Exception:
            shelf = None
        if min_shelf is not None and (shelf is None or shelf < min_shelf): continue
        out.append({"sku": it["wareId"], "name": n, "brand": it.get("brandName") or "—", "price": pr,
                    "owner": it.get("biddingSalespersonName") or "—",
                    "shop": it.get("platformShopName") or "—",
                    "shelf": shelf, "cat": it.get("fullCategoryName1") or "",
                    "create": it.get("createTime") or "",
                    "pic": it.get("mainPic") or "",
                    "url": it.get("jdUrl") or f"https://item.jd.com/{it['wareId']}.html"})
    key = {"cheap": lambda x: x["price"], "exp": lambda x: -x["price"]}.get(sort)
    if key: out.sort(key=key)
    elif max_price is not None: out.sort(key=lambda x: -x["price"])        # 贴近预算优先
    else: out.sort(key=lambda x: x["price"])
    if dedupe:                                                            # 同名型号只留最低价那个
        best, kept = {}, []
        for x in out:
            k = x["name"].strip()
            if k in best:
                if x["price"] < best[k]["price"]:
                    kept[kept.index(best[k])] = x; best[k] = x
                continue
            best[k] = x; kept.append(x)
        out = kept
    return out[:top], len(pool), len(out)


def norm_cat(cat, n=3):
    """「家具---柜类---床头柜」→「家具-柜类-床头柜」"""
    parts = [p.strip() for p in re.split(r"---+", str(cat or "")) if p.strip()]
    return "-".join(parts[:n])


def enrich(out, with_shop=True):
    """补店铺（取自 G采通报备记录）+ 品线 + 品牌到期（取自 assets/品牌品线到期.json）"""
    m_api = None
    if with_shop:
        try:
            _, m_api = get_session("manage")
        except (SystemExit, KeyError, Exception) as e:
            print(f"  [shop lookup skip] {type(e).__name__}: {e}", file=sys.stderr)
    for x in out:
        shop = ""
        if m_api:
            try:
                recs = query_report(m_api, sku=x["sku"])
                shop = next((str(r.get("platformShopName")) for r in recs
                             if r.get("platformShopName") and str(r.get("platformShopName")) != "None"), "")
            except Exception:
                shop = ""
        info = expiry_lookup(shop, x.get("brand"), x.get("cat"))
        r_rate, r_note = rate_lookup(shop, (info or {}).get("line") or x.get("cat"))
        x["rate"], x["rate_note"] = r_rate, r_note
        x["shop"] = shop or "—"
        ln = line_text(info, 24)
        if ln == "—":
            ln = norm_cat(x.get("cat")) or "—"
        x["line"] = ln
        x["expire"] = expire_text(info)
        x["expire_note"] = (info or {}).get("note", "")
        x["expire_warn"] = (info or {}).get("warn", "")
    return out


# ---------------------------------------------------------------- 缩略图
def fetch_thumb(url, size=110):
    """下载商品主图，返回 RGB Image；失败返回 None"""
    if not url:
        return None
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": UA, "Referer": "https://g3.tlwok.com/"})
        if r.status_code != 200 or not r.content:
            return None
        im = Image.open(BytesIO(r.content)).convert("RGB")
        im.thumbnail((size, size), Image.LANCZOS)
        canvas = Image.new("RGB", (size, size), "white")
        canvas.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
        return canvas
    except Exception as e:
        print(f"  [thumb fail] {url[:60]} ... {type(e).__name__}", file=sys.stderr)
        return None


def _wrap(draw, text, font, max_w, max_lines=3):
    lines, cur = [], ""
    for ch in text:
        cand = cur + ch
        if draw.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            lines.append(cur); cur = ch
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines:
        # 最后一行加省略号
        while draw.textlength(lines[-1] + "…", font=font) > max_w and len(lines[-1]) > 1:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "…"
    return lines


def render_cards(top, title, kws):
    """带缩略图的表格 PNG"""
    os.makedirs(OUT_DIR, exist_ok=True)
    W = 1560
    headers = ["备选", "图片", "SKU", "京东价", "品牌", "上架", "店铺", "品线", "费率", "品牌到期", "归属", "商品名"]
    base_w = [50, 108, 148, 100, 78, 68, 118, 148, 82, 156, 68, 356]
    scale = W / sum(base_w)
    widths = [int(w * scale) for w in base_w]
    rh_head, rh_body, pad = 46, 136, 12
    n = max(len(top), 1)
    H = 92 + rh_head + rh_body * n + 36
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((28, 20), title, font=_font(30), fill=(20, 20, 20))
    d.text((28, 60), f"生成 {datetime.now():%Y-%m-%d %H:%M}　候选价取商品库挂网价（memberPrice）　图片为商品库后台主图",
           font=_font(15), fill=(110, 110, 110))

    y = 88
    x = 0
    for i, h in enumerate(headers):
        d.rectangle([x, y, x + widths[i], y + rh_head], fill=HEAD_BG, outline=GRID)
        d.text((x + pad, y + 12), h, font=_font(21), fill=(30, 30, 30))
        x += widths[i]
    y += rh_head

    f_name = _font(17)
    f_meta = _font(19)
    for i, it in enumerate(top, 1):
        x = 0
        row_h = rh_body
        for j, h in enumerate(headers):
            d.rectangle([x, y, x + widths[j], y + row_h], fill=DRow, outline=GRID)
            x0, x1 = x + pad, x + widths[j] - pad
            cw = x1 - x0
            if h == "备选":
                d.text((x0, y + row_h // 2 - 14), f"{i}", font=f_meta, fill=(30, 30, 30))
            elif h == "图片":
                thumb = fetch_thumb(it.get("pic"), size=110)
                if thumb is None:
                    d.rectangle([x0, y + 12, x0 + 110, y + 122], fill=(245, 245, 245), outline=(215, 215, 215))
                    d.text((x0 + 30, y + 58), "无图", font=_font(16), fill=(150, 150, 150))
                else:
                    img.paste(thumb, (x0, y + 13))
                    d.rectangle([x0, y + 13, x0 + 110, y + 123], outline=(225, 225, 225))
            elif h == "SKU":
                d.text((x0, y + row_h // 2 - 14), str(it["sku"]), font=f_meta, fill=(30, 30, 30))
            elif h == "京东价":
                d.text((x0, y + row_h // 2 - 15), f"¥{it['price']:.2f}", font=_font(20), fill=(190, 60, 40))
            elif h == "品牌":
                lines = _wrap(d, it["brand"], f_meta, cw, 3)
                ty = y + row_h // 2 - (len(lines) * 24) // 2
                for ln in lines:
                    d.text((x0, ty), ln, font=f_meta, fill=(30, 30, 30)); ty += 24
            elif h == "店铺":
                lines = _wrap(d, it.get("shop") or "—", _font(16), cw, 2)
                ty = y + row_h // 2 - (len(lines) * 22) // 2
                for ln in lines:
                    d.text((x0, ty), ln, font=_font(16), fill=(30, 30, 30)); ty += 22
            elif h == "费率":
                d.text((x0, y + row_h // 2 - 13), it.get("rate") or "—", font=_font(19), fill=(20, 90, 130))
            elif h == "品线":
                lines = _wrap(d, it.get("line") or "—", _font(15), cw, 3)
                ty = y + row_h // 2 - (len(lines) * 21) // 2
                for ln in lines:
                    d.text((x0, ty), ln, font=_font(15), fill=(45, 45, 45)); ty += 21
            elif h == "品牌到期":
                exp = it.get("expire") or "—"
                warn = it.get("expire_warn") or ("已过期" if "已过期" in exp else ("临期" if "临期" in exp else ""))
                c = (200, 40, 40) if warn in ("临期", "已过期") else (30, 30, 30)
                d.text((x0, y + row_h // 2 - 13), exp, font=_font(15), fill=c)
            elif h == "上架":
                s = it.get("shelf")
                txt = f"{s}天" if s is not None else "—"
                d.text((x0, y + row_h // 2 - 32), txt, font=_font(18), fill=(30, 90, 40))
                if s is not None:
                    mo = s // 30
                    d.text((x0, y + row_h // 2 + 2), f"约{mo}个月", font=_font(14), fill=(120, 120, 120))
            elif h == "归属":
                d.text((x0, y + row_h // 2 - 14), it["owner"], font=f_meta, fill=(30, 30, 30))
            else:  # 商品名
                lines = _wrap(d, it["name"], f_name, cw, 4)
                ty = y + row_h // 2 - (len(lines) * 26) // 2
                for ln in lines:
                    d.text((x0, ty), ln, font=f_name, fill=(45, 45, 45)); ty += 26
            x += widths[j]
        y += row_h

    png = os.path.join(OUT_DIR, f"京东选品_{kws[0]}_{datetime.now():%Y%m%d_%H%M}.png")
    img.save(png)
    return png


def render(top, title, kws):
    return render_cards(top, title, kws)


def write_txt(top, title, kws):
    """可复制的纯文本（给客户直接粘贴）"""
    os.makedirs(OUT_DIR, exist_ok=True)
    now = datetime.now()
    lines = [f"京东选品结果（{len(top)}个）", title, f"查询人：{CFG.get('my_name') or ''}　生成时间：{now:%Y-%m-%d %H:%M}", ""]
    for i, x in enumerate(top, 1):
        shelf = x.get("shelf")
        shelf_line = f"上架：{shelf}天（约{shelf // 30}个月）" if isinstance(shelf, int) else "上架：—"
        lines += [f"{i}）{x['sku']}  ¥{x['price']:.2f}  {x['brand']}",
                  x["name"], shelf_line,
                  f"店铺：{x.get('shop') or '—'}",
                  f"费率：{x.get('rate') or '—'}" + (f"（{x['rate_note']}）" if x.get("rate_note") else ""),
                  f"品线：{x.get('line') or '—'}",
                  f"品牌到期：{x.get('expire') or '—'}" + (f"　注：{x['expire_note']}" if x.get("expire_note") else ""),
                  f"归属：{x['owner']}",
                  x.get("url") or f"https://item.jd.com/{x['sku']}.html",
                  ""]
    if top:
        lo, hi = min(x["price"] for x in top), max(x["price"] for x in top)
        lines.append(f"价格区间：¥{lo:.2f} ~ ¥{hi:.2f}（商品库挂网价）")
    out = os.path.join(OUT_DIR, f"京东选品文本_{kws[0]}_{now:%Y%m%d_%H%M}.txt")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out


def by_sku(sku):
    sess, api = get_session("customer")
    lst = search(api, sku)  # name 参数也匹配 sku
    lst = [x for x in lst if str(x.get("wareId")) == str(sku)] or \
          ((api("/apinew/jd/item/getPage", {"pageNo": 1, "pageSize": 10, "wareId": sku}).get("result") or {}).get("list") or [])
    return [{"sku": x["wareId"], "name": x.get("name") or "", "brand": x.get("brandName") or "—",
             "price": _price(x.get("memberPrice")), "owner": x.get("biddingSalespersonName") or "—",
             "shop": x.get("platformShopName") or "—", "shelf": x.get("shelfDuration"),
             "cat": x.get("fullCategoryName1") or "",
             "pic": x.get("mainPic") or "", "url": x.get("jdUrl")} for x in lst]


if __name__ == "__main__":
    args = sys.argv[1:]
    opt = {"kw": [], "must": [], "exclude": [], "max-price": None, "min-price": None, "min-shelf": None,
           "top": "6", "sort": "near", "sku": None}
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("--"):
            k = a[2:]
            i += 1
            vals = []
            while i < len(args) and not args[i].startswith("--"):
                vals.append(args[i]); i += 1
            if k in ("kw", "must", "exclude", "sku"): opt[k] = vals
            else: opt[k] = vals[0] if vals else None
        else:
            opt["kw"].append(a); i += 1
    if opt["sku"]:
        top = []
        for s in opt["sku"]:
            r = by_sku(s)
            top += r if isinstance(r, list) else [r]
        if not top:
            print("无记录（该 SKU 不在本店铺商品库授权范围）"); sys.exit()
        enrich(top)
        title = "京东选品  SKU直查"
        png = render(top, title, ["SKU直查"])
        txt = write_txt(top, title, ["SKU直查"])
        for i, x in enumerate(top, 1):
            print(f"{i}. {x['sku']} | ¥{x['price']:.2f} | {x['brand']} | 上架{x.get('shelf')}天 | {x.get('shop')} | {x.get('line')} | 到期{x.get('expire')} | 归属{x['owner']} | {x['name'][:40]}")
        print("PNG:", png); print("TXT:", txt); print("JSON:", json.dumps(top, ensure_ascii=False))
        sys.exit()
    if not opt["kw"]:
        print(__doc__); sys.exit()
    top, npool, nfit = select(opt["kw"], opt["must"], opt["exclude"],
                              float(opt["max-price"]) if opt["max-price"] else None,
                              float(opt["min-price"]) if opt["min-price"] else None,
                              int(opt["top"] or 6), opt["sort"] or "near",
                              dedupe=not any(a == "--no-dedupe" for a in args),
                              min_shelf=int(float(opt["min-shelf"])) if opt["min-shelf"] else None)
    enrich(top)
    title = f"京东选品  {' '.join(opt['kw'])}" + (f"  预算≤{opt['max-price']}" if opt["max-price"] else "")
    if opt["min-shelf"]:
        title += f"  上架≥{opt['min-shelf']}天"
    png = render(top, title, opt["kw"]) if top else None
    txt = write_txt(top, title, opt["kw"]) if top else None
    print(f"候选{npool} → 符合{nfit} → 返回{len(top)}")
    for i, x in enumerate(top, 1):
        print(f"{i}. {x['sku']} | ¥{x['price']:.2f} | {x['brand']} | 上架{x.get('shelf')}天 | {x.get('shop')} | {x.get('line')} | 到期{x.get('expire')} | 归属{x['owner']} | {x['name'][:40]}")
    print("PNG:", png)
    print("TXT:", txt)
    print("JSON:", json.dumps(top, ensure_ascii=False))
