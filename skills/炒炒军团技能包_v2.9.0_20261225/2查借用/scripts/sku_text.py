# -*- coding: utf-8 -*-
"""SKU归属查询 → 可复制的纯文本（客户可直接粘贴）
用法: python sku_text.py <SKU1> <SKU2> ...
输出: <out_dir>/SKU归属文本_<n>个_<YYYYMMDD_HHMMSS>.txt
格式: 每个 SKU 一段（商品全名 / 店铺 / 挂网价 / 归属 / 状态），末尾一句结论。
"""
import os, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gct_common import get_session, CFG, MY_NAME
from sku_query import judge

DASH = "—"


def _money(v):
    try:
        return f"¥{float(v):.2f}"
    except Exception:
        return DASH


def _dead_text(r):
    dead = r.get("dead") or []
    if not dead:
        return ""
    from sku_query import STAT_LABEL
    return "、".join(f"{x.get('declarationCode')}={STAT_LABEL.get(x.get('status'), x.get('status'))}" for x in dead)


def _status_text(r):
    st = r["status"]
    dead = _dead_text(r)
    if st == "归我·直接用":
        return "归本人正式报备，可直接使用"
    if st == "归他·借用有效":
        return f"归属他人，本人借用已通过（{r.get('borrow_all') or ''}），可直接使用"
    if st == "归他·借用审批中":
        return (f"归属他人，本人借用审批中（{r.get('borrow_all') or ''}），企微审批通过后可用"
                + (f"；旧单 {dead} 已失效，不计入" if dead else ""))
    if st == "归他·无借用":
        return ("归属他人，本人无可用借用，需先申请借用"
                + (f"（旧单 {dead} 已失效）" if dead else ""))
    return "无报备记录，请核对 SKU"


def build(skus, res, out_dir=None, tag=None):
    out_dir = out_dir or CFG.get("out_dir") or (mlga_data.out_dir("2查借用") if mlga_data else r"D:\MLGA")
    os.makedirs(out_dir, exist_ok=True)
    now = datetime.now()
    title = f"SKU归属核对结果（{len(skus)}个）"
    lines = [title, f"查询人：{MY_NAME}　查询时间：{now:%Y-%m-%d %H:%M}", ""]

    for i, (sku, r) in enumerate(zip(skus, res), 1):
        lines.append(f"{i}）{sku}")
        lines.append(f"商品：{r.get('name') or DASH}")
        lines.append(f"店铺：{r.get('shop') or DASH}")
        rnote = r.get("rate_note") or ""
        lines.append(f"费率：{r.get('rate') or DASH}" + (f"（{rnote}）" if rnote else ""))
        lines.append(f"挂网价：{_money(r.get('price'))}")
        lines.append(f"品线：{r.get('line') or DASH}")
        exp = r.get("expire") or DASH
        warn = r.get("expire_warn") or ""
        lines.append(f"品牌到期：{exp}" + (f"（{warn}）" if warn and warn not in exp else "")
                     + (f"　注：{r['expire_note']}" if r.get("expire_note") else ""))
        owner = (r.get("owner") or DASH)
        si = r.get("si")
        lines.append(f"归属：{owner}" + (f"（{si}）" if si and si != owner else ""))
        lines.append(f"状态：{_status_text(r)}")
        if r.get("latest_jy"):
            lines.append(f"最近借用单：{r.get('jy_si_detail')}")
        lines.append("")

    green = [r for r in res if r["tone"] == "green"]
    yellow = [r for r in res if r["tone"] == "yellow"]
    gray = [r for r in res if r["tone"] == "gray"]
    doing = [r for r in yellow if r.get("doing")]
    need = [r for r in yellow if not r.get("doing")]
    parts = []
    if green:
        parts.append(f"{len(green)} 个可直接使用")
    if doing:
        parts.append(f"{len(doing)} 个借用审批中（待企微通过后可用）")
    if need:
        parts.append(f"{len(need)} 个需先申请借用")
    if gray:
        parts.append(f"{len(gray)} 个无报备记录待核对")
    if parts:
        lines.append("结论：" + "；".join(parts) + "。")
    lines.append("")
    lines.append("口径：借用单只认「方式=借用 + 业务员（发起人）=杨帆」的单；报备商品状态 "
                 "0待点单/40待上架/50已提交/60已出编码 记为有效，10/20/30 记为审批中，"
                 "70已点单/-10取消/-20驳回 不计入。审批结果以企微为准。")

    out = os.path.join(out_dir, f"SKU归属文本_{tag or len(skus)}个_{now:%Y%m%d_%H%M%S}.txt")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return out, "\n".join(lines)


def run(skus, out_dir=None, tag=None):
    _, api = get_session("manage")
    res = [judge(api, s) for s in skus]
    return build(skus, res, out_dir, tag)


if __name__ == "__main__":
    skus = [a for a in sys.argv[1:] if a.isdigit()]
    if not skus:
        print(__doc__); sys.exit()
    path, text = run(skus)
    print(text)
    print("TXT:", path)
