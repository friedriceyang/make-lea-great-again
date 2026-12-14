# -*- coding: utf-8 -*-
"""技能1：SKU归属查询（京东借用视角）
用法:
  python sku_query.py 100342360163 100389347286
  python sku_query.py --code JDJY20251120001

判定（两档颜色）:
  🟢 归我·直接用      正式报备归本人
  🟢 归他·借用已通过   不归本人，但本人JDJY借用在台账中标记「已通过」
  🟡 归他·借用待跟进   不归本人，未申请借用 / 审批中 / 借用中  → 提醒客户
  ⚪ 无记录
"""
import os, sys, json
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gct_common import get_session, query_report, CFG, MY_NAME, PKG_ROOT
from expiry import lookup as expiry_lookup, line_text, expire_text
from rate import rate_text as rate_lookup

from PIL import Image, ImageDraw, ImageFont

FONT = CFG.get("font_path", "C:/Windows/Fonts/msyh.ttc")

GREEN, YELLOW, GRAY = (0, 150, 70), (230, 160, 0), (130, 130, 130)
BG = {"green": (226, 243, 229), "yellow": (255, 244, 190), "gray": (243, 243, 243)}


def _font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def render_table_png(rows, title, out_path, headers=None, widths=None, row_color_key="色", W=1400):
    """rows: list[dict]，row["色"] ∈ green/yellow/gray 决定整行底色与状态列文字色"""
    if not rows:
        rows = [{"提示": "无数据", "色": "gray"}]
    headers = [h for h in (headers or list(rows[0].keys())) if h != "色"]
    fh, fb = _font(22), _font(20)
    widths = widths or [W // len(headers)] * len(headers)
    scale = W / sum(widths); widths = [int(w * scale) for w in widths]
    pad, rh_head, rh_body = 14, 48, 40
    H = 90 + rh_head + rh_body * len(rows) + 40
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    d.text((30, 24), title, font=_font(28), fill=(20, 20, 20))
    d.text((30, 58), f"生成 {datetime.now():%Y-%m-%d %H:%M}   绿=可用　黄=需提醒客户/跟进借用　灰=无记录　红字=品牌到期≤60天",
           font=_font(16), fill=(110, 110, 110))
    y = 90; x = 0
    for i, h in enumerate(headers):
        d.rectangle([x, y, x + widths[i], y + rh_head], fill=(235, 240, 250), outline=(200, 205, 215))
        d.text((x + pad, y + 12), str(h), font=fh, fill=(30, 30, 30)); x += widths[i]
    y += rh_head
    for row in rows:
        tone = row.get("色", "gray")
        fg = {"green": GREEN, "yellow": YELLOW, "gray": GRAY}[tone]
        bg = BG[tone]
        x = 0
        for i, h in enumerate(headers):
            d.rectangle([x, y, x + widths[i], y + rh_body], fill=bg, outline=(220, 224, 232))
            v = str(row.get(h, ""))
            color = fg if h == "状态" else ((205, 30, 30) if (h == "品牌到期" and row.get("到期红")) else (30, 30, 30))
            while d.textlength(v, font=fb) > widths[i] - 2 * pad and len(v) > 4:
                v = v[:-2] + "…"
            d.text((x + pad, y + 8), v, font=fb, fill=color); x += widths[i]
        y += rh_body
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.save(out_path)
    return out_path


# ---- 报备商品状态（type=2 为借用单）------------------------------------
# 来源：g3-manage 前端 chunk 的状态字典
#   0=待点单 10/20/30=待审批 40=待上架 50=已提交 60=已出编码 70=已点单
#   -10=已取消 -20=已驳回 -30=待提交
STAT_LABEL = {0: "待点单", 10: "待审批", 20: "待审批", 30: "待审批", 40: "待上架",
              50: "已提交", 60: "已出编码", 70: "已点单", -10: "已取消",
              -20: "已驳回", -30: "待提交"}
STAT_READY = (0, 40, 50, 60)      # 审批已过、仍可用于报备/上架
STAT_DOING = (10, 20, 30)         # 审批流转中
STAT_DEAD = (70, -10, -20, -30)   # 已点单/取消/驳回，不可再用


def _name(r):
    return (r.get("siSalesPersonName") or "").strip()


def _is_jy(r):
    """借用单：方式=借用（type=2），或单号前缀 JDJY。type=1 为上新（自有报备）。"""
    code = str(r.get("declarationCode") or "")
    t = r.get("type")
    if t == 1 or (code.startswith("JD") and not code.startswith("JDJY")):
        return False
    return t == 2 or code.startswith("JDJY")


def _stat(r):
    try:
        return int(r.get("status"))
    except Exception:
        return None


def judge(api, sku):
    """判定：借用只认「方式=借用 + 业务员（发起人）=杨帆 + 状态未失效」的单。
    上新（type=1）只用于判断归属；借用单是否可用看报备商品状态，审批结果仍以企微为准。"""
    recs = query_report(api, sku=sku)
    new = [r for r in recs if not _is_jy(r)]
    jy = [r for r in recs if _is_jy(r)]
    mine = [r for r in new if _name(r) == MY_NAME]
    others = [r for r in new if _name(r) != MY_NAME]

    # 本人发起的借用：业务员=杨帆
    myjy = sorted([r for r in jy if _name(r) == MY_NAME],
                  key=lambda r: str(r.get("reportTime") or ""), reverse=True)
    ok = [r for r in myjy if _stat(r) in STAT_READY]
    doing = [r for r in myjy if _stat(r) in STAT_DOING or
             (r.get("qwApprovalState") == 1 and _stat(r) not in STAT_DEAD)]
    dead = [r for r in myjy if _stat(r) in STAT_DEAD]
    # 同事的借用单（说明该 SKU 被人借过，但不是本人发起）
    other_jy = [r for r in jy if _name(r) != MY_NAME]

    base = mine or others or ok or myjy or other_jy or jy
    b = base[0] if base else {}
    owner = MY_NAME if mine else ((_name(others[0]) or None) if others else None)
    item_si = (b.get("siUserNameWithItem") or "").strip()
    if owner:
        owner_txt, si_txt = owner, b.get("siCompanyName")
    elif jy:
        owner_txt, si_txt = "他方持有", (item_si or None)   # 纯借用：归属人未知，给出商品所属SI
    else:
        owner_txt, si_txt = None, None

    if mine:
        st, tone = "归我·直接用", "green"
    elif ok:
        st, tone = "归他·借用有效", "green"
    elif doing:
        st, tone = "归他·借用审批中", "yellow"
    elif recs:
        st, tone = "归他·无借用", "yellow"
    else:
        st, tone = "无记录", "gray"

    # 借用列：只列本人发起的单（有效在前、审批中在后）；失效单不进借用列
    tok_all = ([str(r["declarationCode"]) for r in ok] +
               [str(r["declarationCode"]) for r in doing])
    codes_png = ([str(r["declarationCode"]) for r in ok] +
                 [f"{r['declarationCode']}(审批中)" for r in doing])
    if tok_all:
        borrow_all = " ".join(
            [f"{r['declarationCode']}({STAT_LABEL.get(_stat(r), _stat(r))})" for r in ok] +
            [f"{r['declarationCode']}(审批中)" for r in doing])
        if len(tok_all) > 3:
            borrow_all += f" 共{len(tok_all)}单"
    elif dead:
        borrow_all = "无可用借用（历史" + "、".join(
            f"{r['declarationCode']}={STAT_LABEL.get(_stat(r), _stat(r))}" for r in dead[:2]) + "）"
    else:
        borrow_all = "无"
    # PNG 单元格宽度有限：最多 2 个单号，其余收口
    borrow_txt = ("无" if not codes_png else
                  " ".join(codes_png[:2]) + (f" 等{len(codes_png)}单" if len(codes_png) > 2 else ""))
    if not codes_png and dead:
        borrow_txt = "无（历史已失效）"
    myb = ok + doing
    # 最近一张借用单的「报备SI」（用于交叉验证这张单是不是本人账号报的）
    jy_sorted = sorted(jy, key=lambda r: str(r.get("reportTime") or ""), reverse=True)
    latest_jy = jy_sorted[0] if jy_sorted else {}
    _si = (latest_jy.get("siUserName") or "").strip()
    _co = (latest_jy.get("siCompanyName") or "").strip()
    jy_si_txt = "—"
    if latest_jy:
        jy_si_txt = f"{_si or '—'}/{_name(latest_jy) or '—'}"
    jy_si_detail = (f"{latest_jy.get('declarationCode')}｜报备SI={latest_jy.get('siUserName') or '—'}"
                    f"｜{_co or '—'}｜业务员={_name(latest_jy) or '—'}" if latest_jy else "无借用单")
    info = expiry_lookup(b.get("platformShopName"), b.get("brandName"), b.get("category"))
    raw_line = (info or {}).get("line") or b.get("category") or ""
    r_rate, r_note = rate_lookup(b.get("platformShopName"), raw_line)
    return {"sku": sku, "status": st, "tone": tone, "owner": owner_txt, "si": si_txt,
            "item_si": item_si, "item_num": b.get("itemNum"),
            "shop": b.get("platformShopName"), "price": b.get("netPrice"), "name": b.get("name") or "",
            "brand": b.get("brandName") or "", "category": b.get("category") or "",
            "line": (line_text(info, 26) if line_text(info, 26) != "—"
                     else "-".join([p.strip() for p in str(b.get("category") or "").split("---") if p.strip()][:3]) or "—"),
            "expire": expire_text(info), "expire_raw": (info or {}).get("expire", ""),
            "expire_warn": (info or {}).get("warn", ""), "expire_note": (info or {}).get("note", ""),
            "rate": r_rate, "rate_note": r_note,
            "borrow": borrow_txt, "borrow_all": borrow_all, "recs": recs, "myb": myb, "passed": ok,
            "ok": ok, "doing": doing, "dead": dead, "other_jy": other_jy,
            "jy_si": jy_si_txt, "jy_si_detail": jy_si_detail, "latest_jy": latest_jy}


def run(skus, code=None, out_dir=None, tag=None):
    sess, api = get_session("manage")
    res = [judge(api, s) for s in skus]
    rows = [{"SKU": r["sku"], "状态": r["status"], "归属业务员": r["owner"] or "—", "SI公司": r["si"] or "—",
             "店铺": r["shop"] or "—", "费率": r["rate"], "品线": r["line"], "品牌到期": r["expire"],
             "挂网价": r["price"] or "—", "本人借用单": r["borrow"],
             "最近借用单·报备SI": r["jy_si"],
             "商品": str(r["name"])[:20], "色": r["tone"],
             "到期红": r["expire_warn"] in ("临期", "已过期")} for r in res]
    out_dir = out_dir or (mlga_data.out_dir("2查借用") if mlga_data else r"D:\MLGA")
    t = tag or f"{len(skus)}个"
    png = os.path.join(out_dir, f"SKU查询_{t}_{datetime.now():%Y%m%d_%H%M}.png")
    render_table_png(rows, f"SKU归属查询  {t}  ({MY_NAME})", png,
                     headers=["SKU", "状态", "归属业务员", "SI公司", "店铺", "费率", "品线", "品牌到期", "挂网价", "本人借用单", "最近借用单·报备SI", "商品"],
                     widths=[160, 190, 140, 150, 170, 85, 130, 215, 95, 430, 175, 170], W=2400)
    yellow = [r for r in res if r["tone"] == "yellow"]
    doing = [r for r in yellow if r.get("doing")]
    need = [r for r in yellow if not r.get("doing")]
    txt = [f"【SKU归属查询】{MY_NAME}  {datetime.now():%m-%d %H:%M}"]
    g = [r for r in res if r["tone"] == "green"]
    if g:
        txt.append(f"🟢 可用 {len(g)}个：")
        txt += [f"  • {r['sku']} {r['status']}  {r['shop']}  挂网{r['price']}  {str(r['name'])[:14]}"
                + (f"  借用单 {r.get('borrow_all') or r['borrow']}（审批结果以企微为准）" if r["myb"] else "")
                + f"  最近借用单 {r['jy_si_detail']}" for r in g]
    if doing:
        txt.append(f"🟡 借用审批中 {len(doing)}个：")
        txt += [f"  • {r['sku']} 归属{r['owner']}  {r['shop']}  挂网{r['price']}  借用单 {r['borrow_all']}"
                + f"  最近借用单 {r['jy_si_detail']}" for r in doing]
    if need:
        txt.append(f"🟡 归他人·本人无借用，需申请借用 {len(need)}个：")
        txt += [f"  • {r['sku']} 归属{r['owner']}  {r['shop']}  挂网{r['price']}  {str(r['name'])[:14]}"
                + (f"  {r['borrow_all']}" if r.get("dead") else "") for r in need]
    gray = [r for r in res if r["tone"] == "gray"]
    if gray:
        txt.append(f"⚪ 无记录 {len(gray)}个：{', '.join(r['sku'] for r in gray)}")
    txt = "\n".join(txt)
    print(txt); print("PNG:", png)
    return {"rows": rows, "png": png, "text": txt, "results": res}


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit()
    if args[0] == "--code":
        print("单号查询请直接调 gct_common.query_report(code=...)"); sys.exit()
    run([a for a in args if a.isdigit()])
