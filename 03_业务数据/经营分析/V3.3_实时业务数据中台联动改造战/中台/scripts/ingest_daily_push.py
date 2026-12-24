#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日认知拓展 → 中台首页「每日推送」模块。

职责：
1. 读取 reports/认知文章_YYYYMMDD.md（带 front matter）；
2. 转成结构化 JSON，写入 nightcity/data/daily_push.json；
3. 可选调用 build_nightcity.py + verify_nightcity.py，完成上屏与验收。

只写 daily_push.json 与可选重建产物，不碰 ops.db、不改业务表、不对外推送。
"""
import argparse
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(BASE, "reports")
DATA = os.path.join(BASE, "nightcity", "data", "daily_push.json")
MAX_ITEMS = 30


def _norm_date(s):
    s = str(s or "").strip()
    m = re.search(r"(\d{4})[-/]?(\d{2})[-/]?(\d{2})", s)
    if not m:
        return "", ""
    y, mo, d = m.groups()
    return "%s-%s-%s" % (y, mo, d), y + mo + d


def parse_front_matter(txt):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", txt, re.S)
    if not m:
        return {}, txt
    meta = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, m.group(2)


def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda m: '<a href="%s" target="_blank" rel="noopener">%s</a>'
        % (html.escape(m.group(2), quote=True), m.group(1)),
        s,
    )
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def _is_table_sep(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", line))


def _cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def md_to_html(md):
    lines = md.splitlines()
    out, i = [], 0
    n = len(lines)

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        # 表格
        if line.lstrip().startswith("|") and i + 1 < n and _is_table_sep(lines[i + 1]):
            head = _cells(line)
            i += 2
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (
                "".join("<th>%s</th>" % _inline(x) for x in head),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % _inline(x) for x in r) for r in rows),
            ))
            continue

        # 标题
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            lv = min(len(m.group(1)) + 1, 5)
            out.append("<h%d>%s</h%d>" % (lv, _inline(m.group(2).strip()), lv))
            i += 1
            continue

        # 分隔线
        if re.match(r"^\s*-{3,}\s*$", line):
            out.append("<hr>")
            i += 1
            continue

        # 引用块（公式/要点）
        if re.match(r"^\s*>\s?", line):
            buf = []
            while i < n and re.match(r"^\s*>\s?", lines[i]):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]).strip())
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % "<br>".join(_inline(x) for x in buf if x))
            continue

        # 无序列表
        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]).strip())
                i += 1
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % _inline(x) for x in items))
            continue

        # 有序列表
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip())
                i += 1
            out.append("<ol>%s</ol>" % "".join("<li>%s</li>" % _inline(x) for x in items))
            continue

        # 普通段落
        buf = []
        while i < n and lines[i].strip():
            if re.match(r"^(#{1,4})\s+", lines[i]) or re.match(r"^\s*>\s?", lines[i]):
                break
            if re.match(r"^\s*[-*]\s+", lines[i]) or re.match(r"^\s*\d+\.\s+", lines[i]):
                break
            if lines[i].lstrip().startswith("|") and i + 1 < n and _is_table_sep(lines[i + 1]):
                break
            buf.append(lines[i].strip())
            i += 1
        if buf:
            out.append("<p>%s</p>" % _inline(" ".join(buf)))
    return "\n".join(out)


def extract_questions(md):
    lines = md.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if re.match(r"^#{1,4}\s+.*(检验题|问题|自测)", line):
            start = idx + 1
            break
    if start is None:
        return []
    qs = []
    for line in lines[start:]:
        if re.match(r"^#{1,4}\s+", line):
            break
        m = re.match(r"^\s*\d+\.\s+(.+)$", line)
        if m:
            qs.append(m.group(1).strip())
    return qs[:5]


def extract_refs(md):
    refs, seen = [], set()
    for m in re.finditer(r"\[([^\]]+)\]\((https?://[^)]+)\)", md):
        name, url = m.group(1).strip(), m.group(2).strip()
        if url not in seen:
            seen.add(url)
            refs.append({"name": name, "url": url})
    for url in re.findall(r"https?://[^\s)]+", md):
        url = url.rstrip(".,;")
        if url not in seen:
            seen.add(url)
            refs.append({"name": url, "url": url})
    return refs


def find_src(args):
    if args.file:
        return os.path.abspath(args.file)
    files = sorted(glob.glob(os.path.join(REPORTS, "认知文章_*.md")))
    if args.date:
        want = os.path.join(REPORTS, "认知文章_%s.md" % args.date)
        if os.path.exists(want):
            return want
    return files[-1] if files else None


def main():
    ap = argparse.ArgumentParser(description="每日认知拓展 → 中台首页每日推送")
    ap.add_argument("--file", default=None, help="认知文章 md 路径（默认取 reports 最新一篇）")
    ap.add_argument("--date", default=None, help="日期 YYYYMMDD（默认读 front matter / 文件名）")
    ap.add_argument("--no-build", action="store_true", help="只写 daily_push.json，不重建看板")
    ap.add_argument("--max", type=int, default=MAX_ITEMS, help="保留最近 N 篇（默认 30）")
    args = ap.parse_args()

    src = find_src(args)
    if not src or not os.path.exists(src):
        print("未找到认知文章 md（reports/认知文章_YYYYMMDD.md）")
        return 1

    raw = open(src, encoding="utf-8").read()
    meta, body_md = parse_front_matter(raw)
    date_iso, date_key = _norm_date(meta.get("date") or args.date or os.path.basename(src))
    if not date_key:
        print("无法识别日期：%s" % src)
        return 1

    # 归档到 reports/认知文章_YYYYMMDD.md（若来源在别处）
    dest = os.path.join(REPORTS, "认知文章_%s.md" % date_key)
    if os.path.abspath(src) != os.path.abspath(dest):
        os.makedirs(REPORTS, exist_ok=True)
        shutil.copy2(src, dest)
        print("归档: %s" % dest)

    title = meta.get("title") or ""
    if not title:
        m = re.search(r"^#\s+(.+)$", body_md, re.M)
        title = m.group(1).strip() if m else "每日认知拓展"
    issue = meta.get("issue") or ""
    if not issue:
        m = re.search(r"第\s*(\d+)\s*篇", title + body_md)
        issue = m.group(1) if m else "01"
    summary = meta.get("summary") or ""
    if not summary:
        for line in body_md.splitlines():
            if line.strip() and not line.startswith("#"):
                summary = line.strip()
                break
    questions = extract_questions(body_md)
    refs = extract_refs(body_md)
    body_html = md_to_html(body_md)

    item = {
        "date": date_iso,
        "date_key": date_key,
        "issue": str(issue).zfill(2),
        "title": title,
        "difficulty": meta.get("difficulty") or "中档",
        "zpd": meta.get("zpd") or "—",
        "summary": summary,
        "questions": questions,
        "references": refs,
        "body_html": body_html,
        "source_file": os.path.basename(dest),
    }

    existing = []
    if os.path.exists(DATA):
        try:
            old = json.load(open(DATA, encoding="utf-8"))
            existing = old.get("items", []) if isinstance(old, dict) else old
        except Exception as e:
            print("读取旧 daily_push.json 失败：%s" % e)
            return 1

    merged, seen = [], set()
    for it in existing:
        k = it.get("date", "")
        if k == date_iso:
            continue
        if k in seen:
            continue
        seen.add(k)
        merged.append(it)
    merged.append(item)
    merged.sort(key=lambda x: x.get("date", ""), reverse=True)
    merged = merged[: args.max]

    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": "每日认知拓展 · 维果茨基近地发展区（ZPD）",
        "latest_date": merged[0]["date"] if merged else "",
        "items": merged,
    }

    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    if os.path.exists(DATA):
        bak = DATA + ".bak_" + datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(DATA, bak)
        print("备份: %s" % os.path.basename(bak))
    with open(DATA, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print("写入: %s（%d 篇，最新 %s 第 %s 期）" % (
        DATA, len(merged), item["date"], item["issue"]))
    print("  title: %s" % item["title"])
    print("  检验题 %d 道 ｜ 参考来源 %d 条 ｜ 正文 %d 字符" % (
        len(questions), len(refs), len(body_html)))

    if args.no_build:
        print("--no-build：未重建看板")
        return 0

    print("\n重建看板 ...")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "build_nightcity.py")], check=True)
    print("\n验收看板 ...")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "verify_nightcity.py")], check=True)
    print("\n每日推送已写入并完成上屏验收：%s" % dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())