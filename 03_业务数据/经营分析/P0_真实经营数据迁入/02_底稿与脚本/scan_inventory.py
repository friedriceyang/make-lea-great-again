# -*- coding: utf-8 -*-
"""P0 数据源盘点：只读扫描 8 个目录 + 2 个独立文件，输出元数据 JSON 供人工复核。"""
import os, csv, json, re, sys, io
import openpyxl

BASE = r"D:\makeleagreatagain\03_业务数据"

DIRS = [
    ("1_商机档案", r"D:\makeleagreatagain\03_业务数据\商机档案\20261127_杨炒面实战测试"),
    ("2_客户研究", r"D:\makeleagreatagain\03_业务数据\客户研究\20261127_杨炒粉实战"),
    ("3_销售策略", r"D:\makeleagreatagain\03_业务数据\销售策略\20261127_杨炒饼实战"),
    ("4_供货核验", r"D:\makeleagreatagain\03_业务数据\供货核验\20261127_杨炒蛋实战"),
    ("5_数据台账", r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战"),
    ("6_指挥决策", r"D:\makeleagreatagain\03_业务数据\指挥决策\20261127_杨炒饭首轮指挥实战"),
    ("7_执行追踪", r"D:\makeleagreatagain\03_业务数据\执行追踪\20261127_炒炒军团48小时执行战"),
    ("8_业务突破", r"D:\makeleagreatagain\03_业务数据\业务突破\20261127_炒炒军团第三轮业务突破战"),
]

STANDALONE = [
    ("1_商机档案", r"D:\makeleagreatagain\03_业务数据\商机档案\商机台账_广东_20261127.xlsx"),
    ("5_数据台账", r"D:\makeleagreatagain\03_业务数据\数据台账\20261127_杨炒锅实战\04_主台账\台账汇总_20261127.xlsx"),
]

MONEY_KW = {
    "BUDGET": ["预算", "预算金额", "采购预算"],
    "DEAL": ["成交金额", "成交价", "成交额", "中标金额", "中标价", "成交客户", "成交订单"],
    "CONTRACT": ["合同额", "合同金额", "签约金额"],
    "FRAME_UNIT": ["框架单价", "单价", "协议价", "供货价"],
    "DISCOUNT": ["下浮率", "折扣率", "让利"],
    "QUOTE": ["报价", "报价金额", "报价单价"],
}
DEAL_KW = ["成交订单", "成交客户", "成交商品", "成交金额", "我方中标", "回款", "合同额", "订单号", "中标记录", "已签约", "已成交"]

def scan_xlsx(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheets = []
    blob = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        headers = [str(c) for c in rows[0]] if rows and any(c is not None for c in rows[0]) else []
        data_rows = max(0, len(rows) - 1)
        sheets.append({"sheet": ws.title, "rows": data_rows, "headers": headers})
        for r in rows:
            blob.append(" ".join("" if c is None else str(c) for c in r))
    wb.close()
    return {"kind": "xlsx", "sheets": sheets, "blob": "\n".join(blob)}

def scan_csv(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
        rows = list(csv.reader(f))
    headers = rows[0] if rows else []
    data_rows = max(0, len(rows) - 1)
    bad = [i for i, r in enumerate(rows) if headers and len(r) != len(headers)]
    return {"kind": "csv", "rows": data_rows, "headers": headers, "bad_rows": bad[:10]}

def scan_md(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        text = f.read()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    title = next((l.lstrip("# ").strip() for l in lines if l.startswith("#")), "")
    first = next((l for l in lines if not l.startswith("#")), "")
    return {"kind": "md", "title": title, "first": first[:200], "chars": len(text)}

def scan_text(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        text = f.read(4000)
    return {"kind": "text", "head": text[:300]}

def kw_hit(text):
    hits = {}
    for label, kws in MONEY_KW.items():
        found = [k for k in kws if k in text]
        if found:
            hits[label] = found
    deal = [k for k in DEAL_KW if k in text]
    return hits, deal

records = []

def add(source_tag, root, path):
    rel = os.path.relpath(path, root) if root else os.path.basename(path)
    ext = os.path.splitext(path)[1].lower()
    size = os.path.getsize(path)
    rec = {"source": source_tag, "rel": rel, "ext": ext, "size": size, "abs": path}
    try:
        if ext == ".xlsx":
            rec.update(scan_xlsx(path))
        elif ext == ".csv":
            rec.update(scan_csv(path))
        elif ext == ".md":
            rec.update(scan_md(path))
        elif ext in (".py", ".json", ".bak", ".txt"):
            rec.update(scan_text(path))
        else:
            rec["kind"] = "other"
    except Exception as e:
        rec["error"] = repr(e)
    # keyword scan over readable text
    blob = ""
    try:
        if ext in (".md", ".csv", ".py", ".json", ".txt", ".bak"):
            with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
                blob = f.read()
        elif ext == ".xlsx":
            blob = rec.get("blob", "")
    except Exception:
        pass
    hits, deal = kw_hit(blob)
    rec["money_hits"] = hits
    rec["deal_hits"] = deal
    records.append(rec)

for tag, d in DIRS:
    if not os.path.isdir(d):
        records.append({"source": tag, "rel": "<MISSING DIR>", "abs": d, "error": "dir missing"})
        continue
    for dirpath, _, files in os.walk(d):
        for fn in files:
            add(tag, d, os.path.join(dirpath, fn))

for tag, p in STANDALONE:
    add(tag, os.path.dirname(p), p)

out = r"D:\makeleagreatagain\03_业务数据\经营分析\P0_真实经营数据迁入\02_底稿与脚本\inventory_raw.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)

# console summary
for r in records:
    if "error" in r:
        print("ERR", r["abs"], r["error"]); continue
    kind = r["kind"]
    if kind == "xlsx":
        sh = "; ".join(f"{s['sheet']}={s['rows']}行" for s in r["sheets"])
        print(f"[{r['source']}] {r['rel']} | {r['size']}B | xlsx | {sh} | money={list(r['money_hits'])} | deal={r['deal_hits']}")
    elif kind == "csv":
        print(f"[{r['source']}] {r['rel']} | {r['size']}B | csv | {r['rows']}行 | hdr={r['headers'][:8]} | bad={len(r['bad_rows'])} | money={list(r['money_hits'])} | deal={r['deal_hits']}")
    elif kind == "md":
        print(f"[{r['source']}] {r['rel']} | {r['size']}B | md | {r['title'][:40]} | money={list(r['money_hits'])} | deal={r['deal_hits']}")
    else:
        print(f"[{r['source']}] {r['rel']} | {r['size']}B | {kind} | money={list(r['money_hits'])} | deal={r['deal_hits']}")
print("TOTAL", len(records))
