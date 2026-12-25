# -*- coding: utf-8 -*-
"""2查借用 · HTML 交付表渲染（深色科技风，替换原 PNG 截图）。

用法：
    from html_table import render
    render(results, out_path, title="SKU归属查询 4个（杨帆）")

results 为 sku_query.judge() 返回的 dict 列表；纯 CSS 单文件，无外链图片/字体/CDN。
"""
import os
import html
import datetime

HEADERS = ["SKU", "状态", "归属业务员", "SI公司", "店铺", "费率", "品线",
           "商品品牌", "品牌到期", "挂网价", "本人借用单", "最近借用单·报备SI", "商品"]

# 深色科技风色板（与 Night City 中台同源）
TONE = {
    "green": {"fg": "#39ff88", "bg": "rgba(57,255,136,.07)", "line": "#39ff88"},
    "yellow": {"fg": "#fcee0a", "bg": "rgba(252,238,10,.07)", "line": "#fcee0a"},
    "gray": {"fg": "#7d7d95", "bg": "rgba(125,125,149,.07)", "line": "#7d7d95"},
}


def _esc(v):
    return html.escape(str(v if v is not None else ""))


def _row_dict(r):
    expire_red = r["expire_warn"] in ("临期", "已过期")
    return {
        "SKU": r["sku"],
        "状态": r["status"],
        "归属业务员": r["owner"] or "—",
        "SI公司": r["si"] or "—",
        "店铺": r["shop"] or "—",
        "费率": r["rate"],
        "品线": r["line"],
        "商品品牌": r["brand"] or "—",
        "品牌到期": r["expire"],
        "挂网价": ("¥" + str(r["price"])) if r["price"] not in (None, "") else "—",
        "本人借用单": r.get("borrow_all") or r["borrow"],
        "最近借用单·报备SI": r["jy_si"],
        "商品": r["name"] or "—",
        "_tone": r["tone"],
        "_expire_red": expire_red,
    }


def render(results, out_path, title=None):
    rows = [_row_dict(r) for r in results]
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    n_g = sum(r["tone"] == "green" for r in results)
    n_y = sum(r["tone"] == "yellow" for r in results)
    n_x = sum(r["tone"] == "gray" for r in results)
    title = title or f"SKU 归属查询 · {len(rows)} 个"

    th = "".join(f"<th>{_esc(h)}</th>" for h in HEADERS)
    trs = []
    for r in rows:
        tone = TONE[r["_tone"]]
        cells = []
        for h in HEADERS:
            v = _esc(r[h])
            cls = ""
            if h == "状态":
                cls = 'class="pill"'
            elif h == "品牌到期" and r["_expire_red"]:
                cls = 'class="expire-red"'
            elif h == "商品品牌":
                cls = "class=\"brand\""
            elif h == "SKU":
                cls = "class=\"sku\""
            elif h == "挂网价":
                cls = "class=\"price\""
            elif h == "商品":
                cls = "class=\"name\""
            style = f' style="color:{tone["fg"]}"' if h == "状态" else ""
            cells.append(f'<td {cls}{style}>{v}</td>')
        trs.append(
            f'<tr style="background:{tone["bg"]};border-left:3px solid {tone["line"]}">'
            + "".join(cells) + "</tr>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(title)}</title>
<style>
  :root{{
    --bg:#06060b; --bg2:#0d0d16; --pan:rgba(15,15,25,.88); --line:#262638;
    --y:#fcee0a; --c:#00f0ff; --m:#ff2a6d; --p:#8a5cff; --g:#39ff88; --o:#ff7a2f;
    --tx:#e9e9f2; --dim:#7d7d95;
    --hd:"Rajdhani","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
    --mono:"Share Tech Mono","JetBrains Mono",ui-monospace,Menlo,Consolas,"Noto Sans Mono CJK SC",monospace;
  }}
  *{{box-sizing:border-box}}
  body{{
    margin:0; padding:24px 18px 52px; color:var(--tx); font:500 14px/1.45 var(--hd);
    background:
      radial-gradient(1200px 600px at 85% -10%,rgba(255,42,109,.12),transparent 60%),
      radial-gradient(900px 500px at -10% 10%,rgba(0,240,255,.09),transparent 60%),
      var(--bg);
    min-height:100vh; overflow-x:hidden;
  }}
  body:before{{content:"";position:fixed;inset:0;pointer-events:none;z-index:50;
    background:repeating-linear-gradient(0deg,rgba(255,255,255,.028) 0 1px,transparent 1px 3px);mix-blend-mode:overlay}}
  .wrap{{max-width:1560px;margin:0 auto;position:relative;z-index:1}}
  .head{{margin-bottom:16px}}
  .head h1{{font-size:22px;margin:0 0 6px;letter-spacing:.02em;color:#fff;text-shadow:0 0 18px rgba(0,240,255,.25)}}
  .head .meta{{font:12px var(--mono);color:var(--dim)}}
  .legend{{display:flex;gap:18px;flex-wrap:wrap;margin-top:10px;font:12px var(--mono);color:var(--dim)}}
  .legend span::before{{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:7px;vertical-align:middle}}
  .lg-g::before{{background:rgba(57,255,136,.25);border:1px solid var(--g)}}
  .lg-y::before{{background:rgba(252,238,10,.2);border:1px solid var(--y)}}
  .lg-x::before{{background:rgba(125,125,149,.25);border:1px solid var(--dim)}}
  .summary{{margin-top:8px;font:13px var(--mono);color:#c9c9da}}
  .summary b{{color:var(--y)}}
  .card{{background:var(--pan);border:1px solid var(--line);border-radius:12px;overflow:auto;
    box-shadow:0 6px 22px rgba(0,0,0,.45)}}
  table{{border-collapse:collapse;width:100%;min-width:1480px;font-size:13px}}
  thead th{{position:sticky;top:0;background:#12121d;color:var(--c);font:11px var(--mono);letter-spacing:.1em;
    padding:11px 10px;text-align:left;border-bottom:1px solid var(--c);white-space:nowrap;z-index:1}}
  tbody td{{padding:10px 10px;border-bottom:1px solid #1b1b29;vertical-align:top;line-height:1.55}}
  tbody tr:last-child td{{border-bottom:0}}
  tbody tr:hover td{{background:rgba(0,240,255,.05)}}
  .sku{{font-family:var(--mono);font-size:12.5px;white-space:nowrap;color:#c9c9da}}
  .pill{{font-weight:700;white-space:nowrap}}
  .brand{{font-weight:600;color:var(--c);white-space:nowrap}}
  .price{{font:700 13px var(--mono);color:var(--y);white-space:nowrap}}
  .name{{color:#e9e9f2;min-width:220px}}
  .expire-red{{color:#ff5c7a;font-weight:700}}
  .note{{margin-top:14px;font:12px/1.7 var(--mono);color:var(--dim)}}
  @media (max-width:760px){{ .head h1{{font-size:18px}} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <h1>{_esc(title)}</h1>
    <div class="meta">查询人：杨帆　生成时间：{now}</div>
    <div class="legend">
      <span class="lg-g">绿＝可用（归本人 / 本人借用有效）</span>
      <span class="lg-y">黄＝需跟进（审批中 / 无借用需申请）</span>
      <span class="lg-x">灰＝无记录</span>
    </div>
    <div class="summary">可用 <b>{n_g}</b>　｜　跟进 <b>{n_y}</b>　｜　无记录 <b>{n_x}</b>　｜　红字＝品牌到期临期/已过期</div>
  </div>
  <div class="card">
    <table>
      <thead><tr>{th}</tr></thead>
      <tbody>
        {''.join(trs)}
      </tbody>
    </table>
  </div>
  <div class="note">口径：借用单只认「方式=借用 + 业务员（发起人）=杨帆」且状态有效（待点单/待上架/已提交/已出编码）；审批中、已点单/取消/驳回不计入。借用审批结果以企微为准。</div>
</div>
</body>
</html>"""

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    return out_path
