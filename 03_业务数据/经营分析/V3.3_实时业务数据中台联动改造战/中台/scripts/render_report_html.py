# -*- coding: utf-8 -*-
"""
炒炒军团 · 报告 HTML 渲染器（零依赖，仅用 Python 标准库）

用途：把中台 reports 目录下的「晨间扫描_YYYYMMDD.md」「日报_YYYYMMDD.md」
      渲染成 Night City 风格的单文件 HTML，便于每日预览与归档。

边界（保证中台系统正常运行）：
  - 只读 .md，只写同名 .html；不连接 ops.db、不回写任何业务表；
  - 不被 build/verify/serve 流程调用，现有三连重建与看板不受影响；
  - 纯静态、单文件自包含（CSS 内联），不 fetch 本地数据文件。

用法：
  python render_report_html.py                      # 最近一份晨扫 + 最近一份晚扫（预览）
  python render_report_html.py --date 20261211      # 指定日期的晨扫/日报
  python render_report_html.py --all                # 转换 reports 下全部晨扫与日报
  python render_report_html.py path/to/a.md ...     # 显式指定 md 文件
"""

import argparse
import html
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
REPORTS = BASE / "reports"

# ---------- 行内格式化 ----------

def _escape(s: str) -> str:
    return html.escape(s, quote=False)


def inline(s: str) -> str:
    s = _escape(s)
    s = re.sub(r"`([^`]+)`", lambda m: f"<code>{m.group(1)}</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", lambda m: f"<strong>{m.group(1)}</strong>", s)
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        s,
    )
    return s


# ---------- Markdown 块级解析 ----------

def _render_table(block):
    rows = []
    for b in block:
        cells = [c.strip() for c in b.strip().strip("|").split("|")]
        rows.append(cells)
    if len(rows) >= 2 and re.match(r"^[\s:|-]+$", "|".join(rows[1])):
        header, body = rows[0], rows[2:]
    else:
        header, body = rows[0], rows[1:]
    head = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead>"
    bd = "<tbody>" + "".join(
        "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body
    ) + "</tbody>"
    return f'<div class="table-wrap"><table>{head}{bd}</table></div>'


def _render_list(items):
    """items: [(indent, text, ordered_bool)]；按缩进构建嵌套树。"""
    root = {"children": []}
    stack = [(items[0][0], root)]
    for ind, text, ordered in items:
        while len(stack) > 1 and ind <= stack[-1][0]:
            stack.pop()
        node = {"text": text, "ordered": ordered, "children": []}
        stack[-1][1]["children"].append(node)
        stack.append((ind, node))

    def render(node, ordered):
        tag = "ol" if ordered else "ul"
        parts = []
        for ch in node["children"]:
            sub = render(ch, ch["ordered"]) if ch["children"] else ""
            parts.append(f"<li>{inline(ch['text'])}{sub}</li>")
        return f"<{tag}>{''.join(parts)}</{tag}>"

    return render(root, items[0][2])


def _list_block(lines, i):
    """收集从 i 开始的连续列表（含缩进项），返回 (html, next_i)。"""
    items = []
    start_indent = None
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            break
        m_ul = re.match(r"^(\s*)[-*]\s+", line)
        m_ol = re.match(r"^(\s*)\d+\.\s+", line)
        if not (m_ul or m_ol):
            break
        ind = len(m_ul.group(1) if m_ul else m_ol.group(1))
        if start_indent is None:
            start_indent = ind
        if ind < start_indent:
            break
        text = re.sub(r"^(\s*)([-*]|\d+\.)\s+", "", line)
        items.append((ind, text, bool(m_ol)))
        i += 1
    return _render_list(items), i


def parse_md(text: str) -> str:
    lines = text.splitlines()
    out = []
    i, n = 0, len(lines)

    def _is_list(line):
        return re.match(r"^\s*[-*]\s+", line) or re.match(r"^\s*\d+\.\s+", line)

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        # 表格
        if line.lstrip().startswith("|"):
            block = []
            while i < n and lines[i].lstrip().startswith("|"):
                block.append(lines[i].strip())
                i += 1
            out.append(_render_table(block))
            continue

        # 分割线
        if re.match(r"^\s*---+\s*$", line):
            out.append("<hr/>")
            i += 1
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            tag = f"h{min(lvl + 1, 4)}"
            out.append(f"<{tag}>{inline(m.group(2))}</{tag}>")
            i += 1
            continue

        # 引用块
        if line.lstrip().startswith(">"):
            q = []
            while i < n and lines[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(q))}</p></blockquote>")
            continue

        # 列表（有序 / 无序，含缩进项嵌套）
        if re.match(r"^\s*(?:[-*]|\d+\.)\s+", line):
            block, i = _list_block(lines, i)
            out.append(block)
            continue

        # 段落（合并连续普通行）
        para = [line]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not _is_list(lines[i])
            and not lines[i].lstrip().startswith(("|", ">", "#"))
            and not re.match(r"^\s*---+\s*$", lines[i])
        ):
            para.append(lines[i])
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")

    return "\n".join(out)


# ---------- 元信息 ----------

def detect_kind(name: str):
    if "炒面日报" in name:
        return "shaimian", "炒面·热点与标讯", "#39ff88"
    if "晨间扫描" in name:
        return "morning", "晨间扫描", "#fcee0a"
    if "日报" in name:
        return "evening", "晚间简报", "#00f0ff"
    return "general", "经营报告", "#8a5cff"


def extract_date(name: str):
    m = re.search(r"_(\d{8})", name)
    if not m:
        return ""
    d = m.group(1)
    return f"{d[0:4]}-{d[4:6]}-{d[6:8]}"


def extract_h1(text: str) -> str:
    for line in text.splitlines():
        m = re.match(r"^#\s+(.*)$", line)
        if m:
            return m.group(1).strip()
    return ""


# ---------- 模板 ----------

TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__TITLE__</title>
<style>
:root{
  --bg:#06060b;--pan:rgba(15,15,25,.88);--line:#262638;--tx:#e9e9f2;--dim:#7d7d95;
  --y:#fcee0a;--c:#00f0ff;--m:#ff2a6d;--g:#39ff88;--o:#ff7a2f;--p:#8a5cff;
  --acc:__ACC__;
  --hd:'Rajdhani','PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif;
  --mono:'Share Tech Mono','JetBrains Mono',ui-monospace,Menlo,Consolas,'Noto Sans Mono CJK SC',monospace;
}
*{box-sizing:border-box;margin:0}
html{background:var(--bg)}
body{
  color:var(--tx);font:500 14px/1.7 var(--hd);min-height:100vh;
  background:linear-gradient(rgba(5,5,12,.78),rgba(5,5,12,.78)),
    radial-gradient(1200px 600px at 85% -10%,rgba(255,42,109,.12),transparent 60%),
    radial-gradient(900px 500px at -10% 10%,rgba(0,240,255,.09),transparent 60%),var(--bg);
}
body:before{content:"";position:fixed;inset:0;pointer-events:none;z-index:50;
  background:repeating-linear-gradient(0deg,rgba(255,255,255,.028) 0 1px,transparent 1px 3px);mix-blend-mode:overlay}
.wrap{max-width:1060px;margin:0 auto;padding:0 20px 60px}
header.site{position:sticky;top:0;z-index:30;padding:16px 0 12px;margin-bottom:18px;
  background:linear-gradient(rgba(5,5,12,.94),rgba(5,5,12,.88));border-bottom:1px solid var(--line)}
.site-in{max-width:1060px;margin:0 auto;padding:0 20px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.logo{width:42px;height:42px;background:var(--acc);color:#000;font:700 18px/42px var(--hd);text-align:center;
  clip-path:polygon(0 0,calc(100% - 10px) 0,100% 10px,100% 100%,10px 100%,0 calc(100% - 10px));flex:none}
.ttl{flex:1;min-width:200px}
.ttl h1{font-size:20px;font-weight:700;letter-spacing:.02em}
.ttl .meta{font:12px var(--mono);color:var(--dim);margin-top:3px;letter-spacing:.08em}
.badge{font:12px var(--mono);padding:5px 13px;border:1px solid var(--acc);color:var(--acc);background:rgba(0,0,0,.4);
  clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,8px 100%,0 calc(100% - 8px));white-space:nowrap}
article{display:block}
article h2{font-size:17px;font-weight:700;margin:30px 0 12px;padding-left:12px;border-left:3px solid var(--acc);
  letter-spacing:.02em}
article h3{font-size:15px;font-weight:600;margin:18px 0 8px;color:#fff}
article p{margin:8px 0;color:var(--tx)}
article ul,article ol{margin:8px 0;padding-left:22px}
article li{margin:6px 0}
article strong{color:#fff}
article code{font:12px var(--mono);background:rgba(255,255,255,.07);color:var(--acc);padding:1px 6px;border-radius:3px}
article a{color:var(--c);text-decoration:none;border-bottom:1px dashed var(--c)}
article blockquote{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:rgba(255,255,255,.04);
  color:var(--dim);border-radius:0 6px 6px 0}
article blockquote p{margin:2px 0;color:var(--dim)}
article hr{border:0;border-top:1px solid var(--line);margin:24px 0}
.table-wrap{overflow-x:auto;margin:12px 0;border:1px solid var(--line);border-radius:6px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#12121d;text-align:left;font:11px var(--mono);color:var(--acc);letter-spacing:.08em;
  padding:8px 10px;border-bottom:1px solid var(--acc);white-space:nowrap}
td{padding:8px 10px;border-bottom:1px solid #1b1b29;white-space:normal;vertical-align:top;line-height:1.6}
tr:last-child td{border-bottom:0}
tr:hover td{background:rgba(0,240,255,.06)}
footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--line);font:12px var(--mono);color:var(--dim);
  display:flex;flex-wrap:wrap;gap:8px 22px}
footer b{color:var(--acc);font-weight:400}
@media (max-width:640px){
  .wrap,.site-in{padding:0 14px 40px}
  .ttl h1{font-size:16px}
  article h2{font-size:15px}
  th,td{padding:6px 8px;font-size:12px}
}
@media print{
  body{background:#fff;color:#111}
  .table-wrap{overflow:visible}
}
</style>
</head>
<body>
<header class="site">
  <div class="site-in">
    <div class="logo">炒</div>
    <div class="ttl">
      <h1>__H1__</h1>
      <div class="meta">__DATE__ ｜ 生成时间 __GEN__ ｜ 数据源：中台只读台账</div>
    </div>
    <div class="badge">__BADGE__</div>
  </div>
</header>
<div class="wrap">
<article>
__BODY__
</article>
<footer>
  <span>归档：<b>__MDNAME__</b></span>
  <span>渲染器：<b>scripts/render_report_html.py</b></span>
  <span>口径：G采通下单口径 ｜ BI 内部只读不外发</span>
</footer>
</div>
</body>
</html>
"""


def render(md_path: Path) -> Path:
    text = md_path.read_text(encoding="utf-8")
    body = parse_md(text)
    _kind, badge, acc = detect_kind(md_path.name)
    date = extract_date(md_path.name) or "—"
    h1 = extract_h1(text) or md_path.stem
    gen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html_out = (
        TEMPLATE.replace("__ACC__", acc)
        .replace("__BADGE__", badge)
        .replace("__DATE__", date)
        .replace("__GEN__", gen)
        .replace("__H1__", _escape(h1))
        .replace("__MDNAME__", md_path.name)
        .replace("__TITLE__", _escape(h1))
        .replace("__BODY__", body)
    )

    out_path = md_path.with_suffix(".html")
    out_path.write_text(html_out, encoding="utf-8")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="炒炒军团报告 HTML 渲染器")
    ap.add_argument("md", nargs="*", help="显式指定一个或多个 md 文件")
    ap.add_argument("--date", help="指定日期 YYYYMMDD，转换该日晨扫与日报")
    ap.add_argument("--all", action="store_true", help="转换 reports 下全部晨扫与日报")
    args = ap.parse_args()

    if args.md:
        targets = [Path(x) for x in args.md]
    elif args.all:
        targets = sorted(REPORTS.glob("晨间扫描_*.md")) + sorted(REPORTS.glob("日报_*.md"))
    elif args.date:
        targets = sorted(REPORTS.glob(f"晨间扫描_{args.date}.md")) + sorted(
            REPORTS.glob(f"日报_{args.date}.md")
        )
    else:
        am = sorted(REPORTS.glob("晨间扫描_*.md"))
        dm = sorted(REPORTS.glob("日报_*.md"))
        targets = ([am[-1]] if am else []) + ([dm[-1]] if dm else [])

    if not targets:
        print("未找到待转换的 md 报告。")
        return

    for t in targets:
        out = render(t)
        print(f"OK  {t.name}  ->  {out.name}  ({out.stat().st_size} B)")


if __name__ == "__main__":
    main()
