# -*- coding: utf-8 -*-
"""天章纸品报价查询：军网价格体系为准，标准产品库交叉核对。"""
import argparse, glob, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_ROOT = os.path.dirname(HERE)
# 价格体系表默认目录：环境变量 TANGO_DATA_DIR > 包内 data/；找不到时用 --mj/--std 显式指定文件
DEFAULT_DATA_DIR = os.environ.get("TANGO_DATA_DIR") or os.path.join(PKG_ROOT, "data")
MJ_PAT = "天章纸品军网价格体系表*.xlsx"
STD_PAT = "26财年天章标准产品库价格体系*.xlsx"

# ---------------- 数据加载 ----------------

MJ_COLS = [
    ("链路", 1), ("产品名称", 2), ("军网编码", 3), ("军网商品名称", 4),
    ("天章物料", 5), ("军网参考价", 6), ("军网控价", 7), ("单位", 8),
    ("代发价", 9), ("代发毛利", 10), ("批量条件1", 11), ("集采价1", 12),
    ("集采毛利1", 13), ("批量条件2", 14), ("价56", 15), ("批量条件3", 16),
    ("集采价2", 17), ("集采毛利2", 18), ("偏远1-5箱", 19), ("偏远6-56箱", 20),
    ("京东链接", 21), ("妥了网链接", 22), ("妥了网SKU", 23), ("状态", 24),
    ("69码", 25), ("变更备注", 26),
]

# 标准库：sheet -> (header_row, {field: col})
STD_SHEETS = {
    "复印纸": ("复印纸供应链(自主上架-妥了网点单)", 3, {
        "product": 7, "jd": 6, "tlw": 25, "tlw_code": 26, "sku": None, "mat": 28,
        "brand": 5, "unit_note": 9, "qty_start": 10, "spec": 8,
        "p_jd_front": 11, "p_jd_hc": 12, "p_daifa": 14, "p_batch": 16,
        "p_56": 17, "p_112": 19,
    }),
    "打印纸": ("打印纸供应链（妥了网点单）", 3, {
        "product": 8, "jd": 7, "tlw": 15, "tlw_code": 16, "sku": 21, "mat": 20,
        "brand": 5, "unit_note": None, "qty_start": 10, "spec": 9, "jd_code": 6,
        "p_jd_front": 11, "p_jd_hc": 12, "p_daifa": 13, "p_batch": 14,
        "p_56": None, "p_112": None, "code69": 19,
    }),
    "办公文具": ("办公文具供应链（妥了网点单）", 3, {
        "product": 9, "jd": 7, "tlw": 17, "tlw_code": 18, "sku": 19, "mat": 2,
        "brand": 5, "unit_note": 10, "qty_start": 13, "spec": 9, "jd_code": 6,
        "p_jd_front": 11, "p_jd_hc": 12, "p_daifa": 14, "p_batch": None,
        "p_56": None, "p_112": None, "code69": 3, "goodsno": 8,
    }),
    "央采中直": ("央采中直返利模式", 3, {
        "product": 5, "jd": None, "tlw": None, "tlw_code": 14, "sku": None, "mat": 15,
        "brand": 2, "unit_note": 6, "qty_start": None, "spec": 7,
        "p_jd_front": None, "p_jd_hc": None, "p_daifa": None, "p_batch": None,
        "p_56": None, "p_112": None, "code69": None,
        "zz_code": 3, "yc_code": 4, "p_zz": 8, "p_yc": 10, "p_yc_self": 12,
    }),
}

GW_SHEET = ("国网商城（妥了网点单）", 2)


def _clean(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        return ("%.10f" % v).rstrip("0").rstrip(".") if abs(v) < 1e-9 or v != int(v) else str(int(v))
    return str(v).strip()


def _num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace("￥", "").replace(",", "")
        try:
            return float(s)
        except ValueError:
            return None
    return None


def find_file(pattern, explicit=None):
    if explicit:
        return explicit
    if not os.path.isdir(DEFAULT_DATA_DIR):
        sys.exit("数据目录不存在：%s。请用 --mj/--std 指定价格体系表文件，或设置环境变量 TANGO_DATA_DIR 指向表所在目录。" % DEFAULT_DATA_DIR)
    hits = glob.glob(os.path.join(DEFAULT_DATA_DIR, pattern))
    hits = [h for h in hits if not os.path.basename(h).startswith("~$")]
    if not hits:
        sys.exit("找不到数据文件：%s（目录 %s）。可在该目录放入对应 xlsx，或用 --mj/--std 显式指定文件路径。" % (pattern, DEFAULT_DATA_DIR))
    return max(hits, key=os.path.getmtime)


class Data:
    def __init__(self, mj_path=None, std_path=None):
        self.mj_path = find_file(MJ_PAT, mj_path)
        self.std_path = find_file(STD_PAT, std_path)
        self.mj = self._load_mj()
        self.std_rows, self.std_by_mat = self._load_std()
        self.gw = self._load_gw()

    def _load_mj(self):
        wb = openpyxl.load_workbook(self.mj_path, read_only=True, data_only=True)
        ws = wb.worksheets[0]
        recs = []
        for row in ws.iter_rows(min_row=4, values_only=True):
            if not row or not any(v not in (None, "") for v in row):
                continue
            r = {}
            for name, idx in MJ_COLS:
                r[name] = row[idx - 1] if idx - 1 < len(row) else None
            if not (_clean(r["军网编码"]) or _clean(r["产品名称"])):
                continue
            recs.append(r)
        wb.close()
        return recs

    def _load_std(self):
        wb = openpyxl.load_workbook(self.std_path, read_only=True, data_only=True)
        idx, rows = {}, []
        for tag, (sheet, hdr, cols) in STD_SHEETS.items():
            ws = wb[sheet]
            for row in ws.iter_rows(min_row=hdr + 1, values_only=True):
                if not row or not any(v not in (None, "") for v in row):
                    continue
                rec = {"_sheet": tag}
                for f, c in cols.items():
                    if c is None:
                        rec[f] = None
                    else:
                        rec[f] = row[c - 1] if c - 1 < len(row) else None
                if not (_clean(rec.get("product")) or _clean(rec.get("mat"))):
                    continue
                rows.append(rec)
                mat = _clean(rec.get("mat"))
                if mat:
                    idx.setdefault(mat, []).append(rec)
        wb.close()
        return rows, idx

    def _load_gw(self):
        wb = openpyxl.load_workbook(self.std_path, read_only=True, data_only=True)
        sheet, hdr = GW_SHEET
        ws = wb[sheet]
        cols = {"code": 3, "cat": 4, "product": 5, "unit": 6, "gprice": 7,
                "p2": 8, "si_rate": 9, "si_amt": 10, "chan": 11, "daifa": 12,
                "ton": 13, "tlw": 14, "tlw_code": 15, "sku": 16, "state": 2}
        rows = []
        for row in ws.iter_rows(min_row=hdr + 1, values_only=True):
            if not row or not any(v not in (None, "") for v in row):
                continue
            rec = {k: (row[c - 1] if c - 1 < len(row) else None) for k, c in cols.items()}
            if not _clean(rec["product"]):
                continue
            rows.append(rec)
        wb.close()
        return rows


# ---------------- 格式化 ----------------

def money(v):
    n = _num(v)
    if n is None:
        s = _clean(v)
        return s if s and s != "/" else "—"
    return "%.2f" % n


def pct(v):
    n = _num(v)
    return "—" if n is None else "%.2f%%" % (n * 100)


def quote_state(status, kongjia):
    s = _clean(status)
    k = _clean(kongjia)
    price_unknown = (k in ("", "/") or "待定" in k)
    m = re.search(r"替换编码[:：]\s*([0-9]+)", s)
    if m:
        return "⚠ 编码已替换 → 请改用 %s" % m.group(1)
    if "倒挂" in s or "暂不报价" in s:
        return "⚠ 暂不报价（%s）" % s
    if "审核不通过" in s:
        return "✗ 不可报价（%s）" % s
    if "下架" in s:
        return "✗ 已下架（%s）" % s
    if "编码消失" in s:
        return "✗ 编码已消失（%s）" % s
    if "缺失参数" in s:
        return "✗ 未上架（%s）" % s
    if price_unknown:
        return "⚠ 价格待定，不可对外报价（%s）" % (k if k else "控价为空")
    if "在售" in s or "通过" in s:
        return "✓ 可报价（%s）" % s
    if not s:
        return "? 状态未标注，报价前需核实"
    return "? %s" % s


def quality_note(rec):
    notes = []
    if money(rec["代发价"]) == "—":
        notes.append("代发价缺失（表内为空/公式错误），仅可报控价")
    if not _clean(rec["单位"]):
        notes.append("计量单位缺失，报价前向产品部确认")
    if not _clean(rec["妥了网链接"]) or _clean(rec["妥了网链接"]) == "/":
        notes.append("妥了网未上架，无自营店下单链接")
    return notes


def render(rec, d):
    L = []
    code = _clean(rec["军网编码"])
    mat = _clean(rec["天章物料"])
    L.append("━━━━ 天章商品采购信息 ━━━━")
    L.append("产品名称｜%s" % _clean(rec["产品名称"]))
    gname = _clean(rec["军网商品名称"])
    if gname and gname != "/":
        L.append("军网品名｜%s" % gname)
    L.append("军网编码｜%s" % code)
    L.append("天章物料｜%s" % (mat if mat and mat != "/" else "（军网表未标注）"))
    L.append("计量单位｜%s" % (_clean(rec["单位"]) or "（未标注）"))
    c69 = _clean(rec["69码"])
    if c69:
        L.append("69码　  ｜%s" % c69)
    L.append("报价资格｜%s" % quote_state(rec["状态"], rec["军网控价"]))
    for x in quality_note(rec):
        L.append("　　　　　⚠ %s" % x)
    note = _clean(rec["变更备注"])
    if note:
        L.append("变更备注｜%s" % note)

    L.append("")
    L.append("【军网价格】（以此为准）")
    L.append("军网参考价｜%s" % money(rec["军网参考价"]))
    L.append("军网控价　｜%s" % money(rec["军网控价"]))
    daifa = money(rec["代发价"])
    L.append("一件代发（≤5箱）｜%s　毛利率 %s" % (daifa, pct(rec["代发毛利"])))
    c1 = _clean(rec["批量条件1"])
    if c1 and c1 != "/" and money(rec["集采价1"]) != "—":
        L.append("批量集采（%s）｜%s　毛利率 %s" % (c1, money(rec["集采价1"]), pct(rec["集采毛利1"])))
    p56 = money(rec["价56"])
    c2 = _clean(rec["批量条件2"])
    if p56 != "—":
        L.append("批量价格（%s）｜%s" % (c2 if c2 and c2 != "/" else "56-111箱", p56))
    c3 = _clean(rec["批量条件3"])
    if c3 and c3 != "/" and money(rec["集采价2"]) != "—":
        L.append("批量集采（%s）｜%s　毛利率 %s" % (c3, money(rec["集采价2"]), pct(rec["集采毛利2"])))
    f1, f2 = money(rec["偏远1-5箱"]), money(rec["偏远6-56箱"])
    if f1 != "—" or f2 != "—":
        L.append("偏远地区｜1-5箱 %s　｜6-56箱 %s" % (f1, f2))

    L.append("")
    L.append("【采购链接】")
    jd = _clean(rec["京东链接"])
    L.append("京东自营｜%s" % (jd if jd and jd != "/" else "（军网表未标注）"))
    tlw = _clean(rec["妥了网链接"])
    L.append("妥了网下单｜%s" % (tlw if tlw and tlw != "/" else "（军网表未标注，待上架）"))
    sku = _clean(rec["妥了网SKU"])
    L.append("妥了网SKU｜%s" % (sku if sku else "（未标注）"))

    sib = [r for r in d.mj if mat and _clean(r["天章物料"]) == mat and _clean(r["军网编码"]) != code]
    if sib:
        L.append("")
        L.append("【同物料的其他军网编码】")
        for r in sib:
            L.append("　%s｜%s｜代发 %s｜控价 %s｜%s" % (
                _clean(r["军网编码"]), _clean(r["单位"]) or "-",
                money(r["代发价"]), money(r["军网控价"]), _clean(r["状态"]) or "状态未标注"))

    L.append("")
    L.append("【标准库核对】")
    stds = d.std_by_mat.get(mat, []) if mat else []
    supply = [s for s in stds if s["_sheet"] in ("复印纸", "打印纸", "办公文具")]
    other = [s for s in stds if s not in supply]
    if not supply and not other:
        L.append("未在标准产品库找到该物料，链接与SKU仅以军网表为准。")
    for s in supply:
        L.append("〔%s〕%s" % (s["_sheet"], _clean(s.get("product"))))
        jd_s = _clean(s.get("jd"))
        tlw_s = _clean(s.get("tlw"))
        diffs = []
        if jd_s and jd and jd != "/" and _norm_url(jd) != _norm_url(jd_s):
            diffs.append("京东链接不一致：标准库 %s" % jd_s)
        if tlw_s and tlw and tlw != "/" and _norm_url(tlw) != _norm_url(tlw_s):
            diffs.append("妥了网链接不一致：标准库 %s" % tlw_s)
        if jd_s and (not jd or jd == "/"):
            diffs.append("军网表缺京东链接，标准库为 %s" % jd_s)
        if tlw_s and (not tlw or tlw == "/"):
            diffs.append("军网表未上妥了网，标准库链接 %s" % tlw_s)
        sku_s = _clean(s.get("sku"))
        if sku_s and sku and sku_s != sku:
            diffs.append("妥了网SKU不一致：标准库 %s" % sku_s)
        if diffs:
            for x in diffs:
                L.append("　⚠ %s" % x)
        else:
            L.append("　✓ 京东链接 / 妥了网链接一致")
        parts = []
        for label, f in (("京东前台价", "p_jd_front"), ("京东慧采价", "p_jd_hc"),
                         ("代发价", "p_daifa"), ("批量价", "p_batch"), ("56-111箱", "p_56"),
                         ("112箱起", "p_112")):
            if s.get(f) is not None:
                val = money(s.get(f))
                if val != "—":
                    parts.append("%s %s" % (label, val))
        if parts:
            L.append("　标准库价格：" + "｜".join(parts))
        for label, f in (("妥了网编码", "tlw_code"), ("SKU", "sku"),
                         ("天章货号", "goodsno"), ("69码", "code69")):
            v = _clean(s.get(f))
            if v:
                L.append("　%s：%s" % (label, v))
    if supply:
        mismatch = _price_mismatch(rec, supply[0])
        if mismatch:
            L.append("　⚠ 军网与标准库价差：%s（对外报价以军网表为准）" % mismatch)
    if other:
        L.append("")
        L.append("【其他渠道价格参考（非军网渠道，仅供比对）】")
        for s in other:
            parts = []
            for label, f in (("中直G价", "p_zz"), ("央采G价", "p_yc"), ("央采自主点单", "p_yc_self")):
                if s.get(f) is not None:
                    val = money(s.get(f))
                    if val != "—":
                        parts.append("%s %s" % (label, val))
            L.append("〔%s〕%s｜%s" % (s["_sheet"], _clean(s.get("product")), "｜".join(parts) or "无报价"))
            codes = []
            for label, f in (("中直编码", "zz_code"), ("央采编码", "yc_code"), ("妥了网编码", "tlw_code")):
                v = _clean(s.get(f))
                if v:
                    codes.append("%s %s" % (label, v))
            if codes:
                L.append("　" + "｜".join(codes))
    L.append("")
    L.append("【如果是甲方订单，请在备注处附上单号】")
    L.append("【线下对公付款需给我发采购单号及水单】")
    L.append("【需要得力科力普军网厂控转单发我单号】")
    L.append("━━━━━━━━━━━━━━━━━━━")
    return "\n".join(L)


def _norm_url(u):
    u = u.strip().rstrip("/")
    u = re.sub(r"^https?://", "", u)
    u = u.replace("shop.tlwok.com", "www.tlwok.com")
    return u


def _price_mismatch(rec, s):
    pairs = [
        ("一件代发(≤5箱)", rec["代发价"], s.get("p_daifa")),
        ("56-111箱", rec["价56"], s.get("p_56")),
        ("112箱起", rec["集采价2"], s.get("p_112")),
        ("批量", rec["集采价1"], s.get("p_batch")),
    ]
    out = []
    for label, a, b in pairs:
        na, nb = _num(a), _num(b)
        if na is not None and nb is not None and abs(na - nb) >= 0.01:
            out.append("%s 军网 %s / 标准库 %s" % (label, money(a), money(b)))
    return "；".join(out)


def render_candidates(q, recs, d, limit=25):
    L = ["【查询“%s”命中 %d 条，请确认具体型号/编码】" % (q, len(recs))]
    for i, r in enumerate(recs[:limit], 1):
        st = quote_state(r["状态"], r["军网控价"])
        mark = "✓" if st.startswith("✓") else ("⚠" if st.startswith("⚠") else ("✗" if st.startswith("✗") else "?"))
        L.append("%2d. %s %s｜%s｜%s｜代发 %s｜控价 %s｜%s" % (
            i, mark, _clean(r["军网编码"]) or "-", _clean(r["产品名称"]),
            _clean(r["单位"]) or "-", money(r["代发价"]), money(r["军网控价"]), _clean(r["状态"])))
    if len(recs) > limit:
        L.append("……另有 %d 条，请补充品牌/规格（如 A4 70g 5包/箱）进一步筛选。" % (len(recs) - limit))
    return "\n".join(L)


# ---------------- 检索 ----------------

def norm(s):
    return re.sub(r"[\s\-_（）()]", "", _clean(s)).upper()


def _dedupe(recs):
    seen = {}
    def score(x):
        return (bool(_clean(x["单位"])), bool(_num(x["军网控价"])), len(_clean(x["状态"])))
    for r in recs:
        key = (_clean(r["军网编码"]), _clean(r["产品名称"]), _clean(r["天章物料"]))
        if key not in seen or score(r) > score(seen[key]):
            seen[key] = r
    return list(seen.values())


def _rank(r):
    st = quote_state(r["状态"], r["军网控价"])
    return {"✓": 0, "⚠": 1, "?": 2, "✗": 3}.get(st[0], 2)


def lookup(d, q):
    qs = _clean(q)
    if not qs:
        return [], []
    nq = norm(qs)
    exact = []
    for r in d.mj:
        fields = [_clean(r["军网编码"]), _clean(r["天章物料"]), _clean(r["69码"]),
                  _clean(r["妥了网SKU"])]
        jd = re.search(r"item\.jd\.com/(\d+)", _clean(r["京东链接"]))
        tlw = re.search(r"tlwok\.com/item/([\d.]+)", _clean(r["妥了网链接"]))
        if jd:
            fields.append(jd.group(1))
        if tlw:
            fields.append(tlw.group(1))
        if any(f and norm(f) == nq for f in fields):
            exact.append(r)
    if exact:
        return sorted(_dedupe(exact), key=lambda r: (_rank(r), _clean(r["军网编码"]))), []
    kw = [t for t in re.split(r"\s+", qs) if t]
    hits = []
    for r in d.mj:
        blob = norm(" ".join(_clean(r[k]) for k in
                             ("产品名称", "军网商品名称", "军网编码", "天章物料", "69码")))
        # 标准库商品名也参与匹配
        for s in d.std_by_mat.get(_clean(r["天章物料"]), []):
            blob += norm(_clean(s.get("product")))
        if all(norm(t) in blob for t in kw):
            hits.append(r)
    return [], sorted(_dedupe(hits), key=lambda r: (_rank(r), _clean(r["军网编码"])))


def std_fields(s):
    return [_clean(s.get(f)) for f in ("mat", "code69", "goodsno", "sku", "tlw_code", "jd_code")]


def std_lookup(d, q):
    nq = norm(q)
    exact = [s for s in d.std_rows
             if any(f and norm(f) == nq for f in std_fields(s))
             or (re.search(r"item\.jd\.com/(\d+)", _clean(s.get("jd")))
                 and norm(re.search(r"item\.jd\.com/(\d+)", _clean(s.get("jd"))).group(1)) == nq)
             or (re.search(r"tlwok\.com/item/([\d.]+)", _clean(s.get("tlw")))
                 and norm(re.search(r"tlwok\.com/item/([\d.]+)", _clean(s.get("tlw"))).group(1)) == nq)]
    if exact:
        return exact
    kw = [t for t in re.split(r"\s+", q) if t]
    return [s for s in d.std_rows if all(norm(t) in norm(_clean(s.get("product"))) for t in kw)]


def gw_lookup(d, q):
    nq = norm(q)
    exact = [g for g in d.gw if norm(_clean(g["code"])) == nq or norm(_clean(g["sku"])) == nq]
    if exact:
        return exact
    kw = [t for t in re.split(r"\s+", q) if t]
    return [g for g in d.gw if all(norm(t) in norm(_clean(g["product"])) for t in kw)]


def render_std_only(rows):
    out = []
    for s in rows:
        L = ["━━━━ 标准库商品信息（军网表未收录，不可走军网报价）━━━━"]
        L.append("产品名称｜%s" % _clean(s.get("product")))
        meta = []
        for label, f in (("品牌", "brand"), ("物料", "mat"), ("规格", "spec"),
                         ("单位", "unit_note"), ("起发量", "qty_start")):
            v = _clean(s.get(f))
            if v:
                meta.append("%s %s" % (label, v))
        if meta:
            L.append("｜".join(meta))
        for label, f in (("69码", "code69"), ("天章货号", "goodsno"), ("妥了网编码", "tlw_code"),
                         ("妥了网SKU", "sku"), ("中直编码", "zz_code"), ("央采编码", "yc_code")):
            v = _clean(s.get(f))
            if v:
                L.append("%s｜%s" % (label, v))
        L.append("")
        L.append("【供应价格】")
        parts = []
        for label, f in (("京东前台价", "p_jd_front"), ("京东慧采价", "p_jd_hc"),
                         ("一件代发", "p_daifa"), ("批量", "p_batch"),
                         ("56-111箱", "p_56"), ("112箱起", "p_112"),
                         ("中直G价", "p_zz"), ("央采G价", "p_yc"), ("央采自主点单", "p_yc_self")):
            v = money(s.get(f))
            if v != "—":
                parts.append("%s %s" % (label, v))
        L.append("｜".join(parts) if parts else "表内无报价")
        L.append("")
        L.append("【采购链接】")
        L.append("京东自营｜%s" % (_clean(s.get("jd")) or "（无）"))
        L.append("妥了网下单｜%s" % (_clean(s.get("tlw")) or "（无）"))
        L.append("━━━━━━━━━━━━━━━━━━━")
        out.append("\n".join(L))
    return "\n\n".join(out)


def render_gw(g):
    L = ["━━━━ 国网商城参考信息（非军网渠道，仅作报价参考）━━━━"]
    L.append("天章商品名称｜%s" % _clean(g["product"]))
    L.append("国网产品编码｜%s" % _clean(g["code"]))
    L.append("品类/单位｜%s｜%s" % (_clean(g["cat"]), _clean(g["unit"])))
    L.append("上架情况｜%s" % (_clean(g["state"]) or "未标注"))
    L.append("")
    L.append("【国网价格】（国网渠道口径，不适用军网）")
    L.append("国网控价（G价）｜%s" % money(g["gprice"]))
    L.append("国网代发价　　｜%s" % money(g["daifa"]))
    L.append("国网代发吨价　｜%s" % money(g["ton"]))
    L.append("P2扣点｜%s　SI收益率｜%s" % (pct(g["p2"]) if _num(g["p2"]) is not None else _clean(g["p2"]),
                                     pct(g["si_rate"])))
    L.append("")
    L.append("【采购链接】")
    L.append("妥了网下单｜%s" % (_clean(g["tlw"]) or "（无）"))
    L.append("商品编码｜%s　SKU｜%s" % (_clean(g["tlw_code"]) or "—", _clean(g["sku"]) or "—"))
    L.append("━━━━━━━━━━━━━━━━━━━")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="+")
    ap.add_argument("--mj")
    ap.add_argument("--std")
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args()
    q = " ".join(a.query)
    d = Data(a.mj, a.std)
    exact, hits = lookup(d, q)
    recs = exact or hits
    if recs:
        if exact or len(recs) == 1:
            text = "\n\n".join(render(r, d) for r in recs)
        else:
            text = render_candidates(q, recs, d, a.limit)
    else:
        s_rows = std_lookup(d, q)
        g_rows = gw_lookup(d, q)
        if s_rows and len(s_rows) <= 3:
            extra = ("\n\n" + render_gw(g_rows[0])) if g_rows and len(g_rows) == 1 else ""
            text = render_std_only(s_rows[:3]) + extra
        elif g_rows and len(g_rows) <= 3 and not s_rows:
            text = "\n\n".join(render_gw(g) for g in g_rows[:3])
        elif s_rows or g_rows:
            L = ["【标准库/国网命中多条，军网表未收录】"]
            for i, s in enumerate(s_rows[:20], 1):
                L.append("%2d. %s｜%s｜%s｜代发 %s" % (
                    i, _clean(s.get("mat")) or "-", _clean(s.get("product")),
                    _clean(s.get("brand")), money(s.get("p_daifa"))))
            for i, g in enumerate(g_rows[:20], 1):
                L.append("%2d. 国网 %s｜%s｜G价 %s" % (
                    i, _clean(g["code"]), _clean(g["product"]), money(g["gprice"])))
            L.append("请补充品牌+规格或编码进一步确认。")
            text = "\n".join(L)
        else:
            text = ("未找到“%s”。请提供军网编码、天章物料、69码、妥了网SKU，"
                    "或品牌+规格（如“新绿天章 A4 70g 8包/箱”）." % q)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("已保存 %s" % a.out)
    else:
        print(text)


if __name__ == "__main__":
    main()
