# -*- coding: utf-8 -*-
"""生成“一键复制”报价网页：客户版（对外）+ 内部版（含控价/毛利/核对）。"""
import argparse, json, os, re, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tango_quote as tq

TEMPLATE = os.path.join(HERE, "..", "assets", "copy_page.html")
DEFAULT_OUT = os.path.join(mlga_data.out_dir("3查纸品") if mlga_data else r"D:\MLGA", "天章报价复制台.html")

# 客户版固定脚注（每份报价最下面必须带这几行，改文案只改这里；顺序即输出顺序）
FOOTER_LINES = [
    "【如果是甲方订单，请在备注处附上单号】",
    "【线下对公付款需在群内发采购单号及水单】",
    "【需要得力科力普军网厂控转单请在群内发单号】",
]


def tier_lines(rec, unit="箱"):
    out = []
    p = tq.money(rec["代发价"])
    if p != "—":
        out.append(("一件代发（≤5箱）" if unit == "箱" else "一件代发", p))
    c1 = tq._clean(rec["批量条件1"])
    p1 = tq.money(rec["集采价1"])
    if p1 != "—":
        out.append(("批量集采（%s）" % (c1 if c1 and c1 != "/" else "＞5箱"), p1))
    p56 = tq.money(rec["价56"])
    if p56 != "—":
        c2 = tq._clean(rec["批量条件2"])
        label = re.sub(r"箱.*$", "箱", c2) if c2 and c2 != "/" else "56-111箱"
        if not label.endswith("箱"):
            label = "56-111箱"
        out.append(("批量（%s）" % label, p56))
    c3 = tq._clean(rec["批量条件3"])
    p2 = tq.money(rec["集采价2"])
    if p2 != "—":
        out.append(("集采（%s）" % (c3 if c3 and c3 != "/" else "112箱起"), p2))
    return out


def client_text(rec):
    code = tq._clean(rec["军网编码"])
    unit = tq._clean(rec["单位"]) or "箱"
    L = ["【天章报价】%s" % tq._clean(rec["产品名称"]), "品牌：天章 TANGO", ""]
    L.append("军网编码：%s" % code)
    L.append("计价单位：%s" % unit)
    L.append("")
    for label, price in tier_lines(rec, unit):
        L.append("%s：%s 元/%s" % (label, price, unit))
    f1, f2 = tq.money(rec["偏远1-5箱"]), tq.money(rec["偏远6-56箱"])
    if f1 != "—" or f2 != "—":
        parts = []
        if f1 != "—":
            parts.append("1-5箱 %s 元/%s" % (f1, unit))
        if f2 != "—":
            parts.append("6-56箱 %s 元/%s" % (f2, unit))
        L.append("偏远地区：" + "；".join(parts))
    L.append("")
    L.append("报价含税包到，不含上岛；西藏、宁夏、青海不接单。")
    L.append("")
    jd = tq._clean(rec["京东链接"])
    tlw = tq._clean(rec["妥了网链接"])
    if jd and jd != "/":
        L.append("京东参考：%s" % jd)
    if tlw and tlw != "/":
        L.append("妥了网下单：%s" % tlw)
    L.append("")
    L.extend(FOOTER_LINES)
    return "\n".join(L).strip()


def pick(d, q):
    exact, hits = tq.lookup(d, q)
    recs = exact or hits
    if not recs:
        sys.exit("未找到「%s」，请用军网编码/物料/更完整的型号再试。" % q)
    if len(recs) > 1:
        seen = {tq._clean(r["产品名称"]) for r in recs}
        if len(seen) > 1:
            print("命中多条，请指定军网编码：", file=sys.stderr)
            for r in recs[:15]:
                print("  %s｜%s｜%s" % (tq._clean(r["军网编码"]), tq._clean(r["产品名称"]),
                                        tq._clean(r["单位"]) or "-"), file=sys.stderr)
            sys.exit(2)
    best = sorted(recs, key=lambda r: (tq._rank(r), -1 if tq._num(r["军网控价"]) else 0))[0]
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="+")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--mj")
    ap.add_argument("--std")
    a = ap.parse_args()
    q = " ".join(a.query)
    d = tq.Data(a.mj, a.std)
    # 支持一次报多款：编码/关键词之间用 , ， ; 分隔
    tokens = [t.strip() for t in re.split(r"[,，;；]", q) if t.strip()] or [q]
    recs = []
    for t in tokens:
        rec = pick(d, t)
        if all(tq._clean(rec["军网编码"]) != tq._clean(r["军网编码"]) for r in recs):
            recs.append(rec)
    if not recs:
        sys.exit("没有可用记录。")

    client = "\n\n".join(client_text(r) for r in recs)
    inner = "\n\n".join(tq.render(r, d) for r in recs)
    names = [tq._clean(r["产品名称"]) for r in recs]
    codes = [tq._clean(r["军网编码"]) for r in recs]
    if len(recs) == 1:
        short = (names[0].replace("天章(TANGO)", "").replace("天章（TANGO）", "")
                     .replace("打印纸复印纸", "复印纸").strip())
        meta = "%s ｜ %s" % (short[:26], codes[0])
    else:
        meta = "%d 款商品 ｜ %s" % (len(recs), "、".join(codes))
    tpl = open(TEMPLATE, encoding="utf-8").read()
    html = (tpl.replace("{{TITLE}}", "天章报价 · 一键复制")
               .replace("{{META}}", meta)
               .replace("{{CLIENT_JSON}}", json.dumps(client, ensure_ascii=False))
               .replace("{{INNER_JSON}}", json.dumps(inner, ensure_ascii=False)))
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("已生成 %s（%d 款：%s）" % (out, len(recs), "、".join(codes)))


if __name__ == "__main__":
    main()
