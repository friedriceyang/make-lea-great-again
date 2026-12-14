import os, re, json, zipfile, xml.etree.ElementTree as ET
from collections import Counter

ROOT = r"H:/makeleagreatagain"
OUT = r"H:/makeleagreatagain/07_Phase2_WorkBuddy版/_xlsx_json"
NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
T = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"


def col_num(ref):
    m = re.match(r"([A-Z]+)", ref or "")
    if not m:
        return 0
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n


def cell_val(c, shared):
    typ = c.get("t")
    f = c.find("m:f", NS)
    formula = f.text if f is not None and f.text else None
    v = c.find("m:v", NS)
    isel = c.find("m:is", NS)
    if typ == "inlineStr" and isel is not None:
        txt = "".join((x.text or "") for x in isel.iter(T))
        return txt, formula
    if v is None or v.text is None:
        return "", formula
    raw = v.text
    if typ == "s":
        try:
            return shared[int(raw)], formula
        except Exception:
            return raw, formula
    if typ == "b":
        return ("TRUE" if raw == "1" else "FALSE"), formula
    return raw, formula


def parse_xlsx(path):
    res = {"file": path, "sheets": [], "errors": []}
    try:
        with zipfile.ZipFile(path, "r") as z:
            names = set(z.namelist())
            shared = []
            if "xl/sharedStrings.xml" in names:
                try:
                    ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
                    for si in ss.findall("m:si", NS):
                        shared.append("".join((t.text or "") for t in si.iter(T)))
                except Exception as e:
                    res["errors"].append("sharedStrings parse: " + repr(e))
            wb = ET.fromstring(z.read("xl/workbook.xml"))
            rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            relmap = {rel.get("Id"): rel.get("Target") for rel in rels}
            for s in wb.findall("m:sheets/m:sheet", NS):
                name = s.get("name")
                rid = s.get(RID)
                target = relmap.get(rid, "")
                if target.startswith("/"):
                    target = target.lstrip("/")
                elif not target.startswith("xl/"):
                    target = "xl/" + target
                sheet = {
                    "name": name,
                    "target": target,
                    "dimension": None,
                    "merged_cells": [],
                    "row_count": 0,
                    "data_row_count": 0,
                    "col_count": 0,
                    "header_row": None,
                    "headers": [],
                    "sample_rows": [],
                    "formula_count": 0,
                    "formulas": [],
                    "blank_cells": 0,
                    "duplicate_rows": 0,
                    "duplicate_examples": [],
                    "numeric_stats": {},
                    "date_like_columns": [],
                    "key_columns": [],
                    "errors": [],
                }
                try:
                    root = ET.fromstring(z.read(target))
                    dim = root.find("m:dimension", NS)
                    if dim is not None:
                        sheet["dimension"] = dim.get("ref")
                    sheet["merged_cells"] = [mc.get("ref") for mc in root.findall(".//m:mergeCell", NS)]
                    rows = []
                    for row in root.findall(".//m:sheetData/m:row", NS):
                        cells = {}
                        for c in row.findall("m:c", NS):
                            ref = c.get("r", "")
                            col = col_num(ref)
                            val, formula = cell_val(c, shared)
                            cells[col] = {"ref": ref, "v": val, "f": formula, "t": c.get("t")}
                            if formula:
                                sheet["formula_count"] += 1
                                if len(sheet["formulas"]) < 50:
                                    sheet["formulas"].append({"cell": ref, "formula": formula, "cached": val})
                        if cells:
                            rows.append({"r": int(row.get("r", 0)), "cells": cells})
                    sheet["row_count"] = len(rows)
                    nonempty = [r for r in rows if any(str(c["v"]).strip() for c in r["cells"].values())]
                    if not nonempty:
                        res["sheets"].append(sheet)
                        continue
                    header_row = None
                    for r in nonempty[:10]:
                        if sum(1 for c in r["cells"].values() if str(c["v"]).strip()) >= 2:
                            header_row = r
                            break
                    if header_row is None:
                        header_row = nonempty[0]
                    sheet["header_row"] = header_row["r"]
                    cols = sorted(header_row["cells"].keys())
                    sheet["col_count"] = len(cols)
                    headers = []
                    for i, col in enumerate(cols, 1):
                        h = str(header_row["cells"][col]["v"]).strip()
                        headers.append(h if h else "col_%d" % i)
                    sheet["headers"] = headers
                    data = [r for r in nonempty if r["r"] > header_row["r"]]
                    sheet["data_row_count"] = len(data)
                    seen = Counter()
                    examples = {}
                    for r in data:
                        vals = tuple(str(r["cells"].get(c, {}).get("v", "")).strip() for c in cols)
                        if any(vals):
                            seen[vals] += 1
                            if seen[vals] == 2 and len(examples) < 5:
                                examples[vals] = r["r"]
                        for c in cols:
                            if c not in r["cells"] or not str(r["cells"][c]["v"]).strip():
                                sheet["blank_cells"] += 1
                    sheet["duplicate_rows"] = sum(v - 1 for v in seen.values() if v > 1)
                    sheet["duplicate_examples"] = [{"row": rn, "values": list(vals)[:8]} for vals, rn in examples.items()]
                    for idx, h in enumerate(headers):
                        col = cols[idx]
                        vals = [str(r["cells"].get(col, {}).get("v", "")).strip() for r in data]
                        vals = [v for v in vals if v]
                        if any(k in h for k in ["金额", "amt", "数量", "qty", "单价", "price", "预算", "费用"]):
                            nums = []
                            for v in vals:
                                s = re.sub(r"[,￥¥\s]", "", v)
                                try:
                                    nums.append(float(s))
                                except Exception:
                                    pass
                            if nums:
                                sheet["numeric_stats"][h] = {
                                    "count": len(nums),
                                    "sum": round(sum(nums), 2),
                                    "min": min(nums),
                                    "max": max(nums),
                                    "zero": sum(1 for n in nums if n == 0),
                                    "negative": sum(1 for n in nums if n < 0),
                                }
                        if any(k in h for k in ["日期", "时间", "date", "截止", "到期", "下单"]):
                            sheet["date_like_columns"].append({"header": h, "nonempty": len(vals), "sample": vals[:3], "min_lex": min(vals) if vals else None, "max_lex": max(vals) if vals else None})
                        if any(k in h.lower() for k in ["订单", "单号", "编号", "order", "客户", "cust", "sku", "商品", "状态", "status"]):
                            sheet["key_columns"].append({"header": h, "nonempty": len(vals), "distinct": len(set(vals)), "sample": vals[:5]})
                    for r in data[:8]:
                        sheet["sample_rows"].append({
                            "row": r["r"],
                            "values": {headers[i]: str(r["cells"].get(c, {}).get("v", ""))[:120] for i, c in enumerate(cols)},
                        })
                except Exception as e:
                    sheet["errors"].append("sheet parse: " + repr(e))
                res["sheets"].append(sheet)
    except Exception as e:
        res["errors"].append("workbook parse: " + repr(e))
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    files = []
    for dp, dns, fns in os.walk(ROOT):
        for fn in fns:
            if fn.lower().endswith(".xlsx"):
                files.append(os.path.join(dp, fn))
    files.sort()
    summary = {"total_xlsx": len(files), "parsed": 0, "failed": [], "files": []}
    for p in files:
        r = parse_xlsx(p)
        base = os.path.basename(p)
        with open(os.path.join(OUT, base + ".json"), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=2)
        summary["files"].append({
            "file": p,
            "sheets": len(r["sheets"]),
            "errors": r["errors"],
            "json": os.path.join(OUT, base + ".json"),
        })
        if r["errors"]:
            summary["failed"].append({"file": p, "errors": r["errors"]})
        else:
            summary["parsed"] += 1
    with open(os.path.join(OUT, "xlsx_parse_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps({"total": summary["total_xlsx"], "parsed": summary["parsed"], "failed": summary["failed"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
