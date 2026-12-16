# -*- coding: utf-8 -*-
"""
六视角圆桌 Markdown -> 单文件 HTML（零第三方依赖）。
读取 99 收敛 + 01-06 六棒 + 00 事实底稿，输出手机优先的暗色对话实录。
"""
import re
import html
import pathlib

BASE = pathlib.Path(
    r"D:\makeleagreatagain\03_业务数据\经营分析"
    r"\V3.3_实时业务数据中台联动改造战\中台\work\roundtable_20261215"
)
OUT = BASE / "炒炒军团六视角圆桌_20261215.html"

# key: (文件名, 导航短名, 卡片名, 身份, 主题色, 头像字, 棒次标签)
SECTIONS = [
    ("99", "99_共识与分歧.md", "收敛", "主持人", "六方共识 · 真实分歧 · 30 天行动", "host", "汇", "最终建议"),
    ("01", "01_luoyonghao.md", "罗永浩", "第 1 棒 · 产品主义", "硬碰硬 / 用户真诚 / 决策主线", "luo", "罗", "ROUND 01"),
    ("02", "02_huashu.md", "花叔", "第 2 棒 · 最小验证", "真实麻烦 / 下场听劝 / 小步快跑", "hua", "花", "ROUND 02"),
    ("03", "03_zhangyiming.md", "张一鸣", "第 3 棒 · 数据机制", "简单问题 / 指标拐点 / 延迟满足", "zhang", "鸣", "ROUND 03"),
    ("04", "04_tudou.md", "土豆姐", "第 4 棒 · 验证护栏", "确定性校验 / 反空转 / 防刷", "tudou", "豆", "ROUND 04"),
    ("05", "05_musk.md", "马斯克", "第 5 棒 · 第一性删减", "删冗余 / 瓶颈 / 自动化边界", "musk", "马", "ROUND 05"),
    ("06", "06_jobs.md", "乔布斯", "第 6 棒 · 聚焦收敛", "做减法 / 端到端 / 手机一屏", "jobs", "乔", "ROUND 06"),
    ("00", "00_事实底稿.md", "事实底稿", "共同输入 · 只读核查", "所有数字以本底稿与实查为准", "fact", "据", "APPENDIX"),
]

COLORS = {
    "host":  ("#22d3ee", "rgba(34,211,238,.16)"),
    "luo":   ("#ff6b6b", "rgba(255,107,107,.16)"),
    "hua":   ("#ffb454", "rgba(255,180,84,.16)"),
    "zhang": ("#4da3ff", "rgba(77,163,255,.16)"),
    "tudou": ("#5be08a", "rgba(91,224,138,.16)"),
    "musk":  ("#c084fc", "rgba(192,132,252,.16)"),
    "jobs":  ("#e6edf3", "rgba(230,237,243,.14)"),
    "fact":  ("#8aa0c8", "rgba(138,160,200,.14)"),
}


# ---------------- 行内 ----------------
def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    codes = []

    def stash(m):
        codes.append(m.group(1))
        return "\x00C%d\x00" % (len(codes) - 1)

    s = re.sub(r"`([^`]+)`", stash, s)
    s = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        s,
    )
    s = re.sub(r"\*\*([^*]+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"__([^_]+?)__", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*([^*\n]+?)\*(?![\*\w])", r"<em>\1</em>", s)

    def unstash(m):
        return "<code>%s</code>" % codes[int(m.group(1))]

    s = re.sub(r"\x00C(\d+)\x00", unstash, s)
    return s


def is_table_delim(line: str) -> bool:
    t = line.strip()
    if "|" not in t or "-" not in t:
        return False
    cells = [c.strip() for c in t.strip("|").split("|")]
    return all(re.fullmatch(r":?-{2,}:?", c or "---") for c in cells) and len(cells) > 0


def split_row(line: str):
    t = line.strip()
    if t.startswith("|"):
        t = t[1:]
    if t.endswith("|"):
        t = t[:-1]
    return [c.strip() for c in t.split("|")]


def is_block_start(stripped: str, nxt: str = "") -> bool:
    if not stripped:
        return True
    if stripped.startswith("```"):
        return True
    if re.match(r"#{1,6}\s+", stripped):
        return True
    if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
        return True
    if stripped.startswith(">"):
        return True
    if re.match(r"^(\s*)([-*+]|\d+[.)])\s+", stripped):
        return True
    if "|" in stripped and is_table_delim(nxt):
        return True
    return False


# ---------------- 块级 ----------------
def md_to_html(text: str) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    n = len(lines)
    out = []
    i = 0

    while i < n:
        raw = lines[i]
        st = raw.strip()

        if not st:
            i += 1
            continue

        # 代码块
        if st.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # 跳过结束围栏（若越界也无妨）
            out.append(
                '<pre class="codeblock"><code>%s</code></pre>'
                % html.escape("\n".join(buf), quote=False)
            )
            continue

        # 分隔线
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", st):
            out.append("<hr/>")
            i += 1
            continue

        # 标题
        m = re.match(r"(#{1,6})\s+(.*)", st)
        if m:
            lv = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2).strip()), lv))
            i += 1
            continue

        # 表格
        if "|" in st and i + 1 < n and is_table_delim(lines[i + 1]):
            head = split_row(st)
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join("<th>%s</th>" % inline(c) for c in head)
            body = []
            for r in rows:
                # 补齐列数
                if len(r) < len(head):
                    r = r + [""] * (len(head) - len(r))
                body.append(
                    "<tr>%s</tr>"
                    % "".join("<td>%s</td>" % inline(c) for c in r[: len(head)])
                )
            out.append(
                '<div class="table-wrap"><table><thead><tr>%s</tr></thead>'
                "<tbody>%s</tbody></table></div>" % (thead, "".join(body))
            )
            continue

        # 引用
        if st.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            # 内部按空行分段
            paras = []
            cur = []
            for b in buf:
                if not b.strip():
                    if cur:
                        paras.append(" ".join(x.strip() for x in cur))
                        cur = []
                else:
                    cur.append(b)
            if cur:
                paras.append(" ".join(x.strip() for x in cur))
            inner = "".join("<p>%s</p>" % inline(p) for p in paras if p)
            out.append("<blockquote>%s</blockquote>" % inner)
            continue

        # 列表（用带缩进的 div 稳定渲染，避免深层嵌套标签错配）
        lm = re.match(r"^(\s*)([-*+]|(\d+)[.)])\s+(.*)$", raw)
        if lm:
            indent = len(lm.group(1).replace("\t", "    "))
            depth = min(indent // 2, 4)
            ordered_num = lm.group(3)
            marker = (ordered_num + ".") if ordered_num else "•"
            content = inline(lm.group(4).strip())
            out.append(
                '<div class="li" style="padding-left:%dpx">'
                '<span class="mk">%s</span><span class="lt">%s</span></div>'
                % (8 + depth * 16, marker, content)
            )
            i += 1
            continue

        # 普通段落（合并到下一个块起始）
        buf = [st]
        i += 1
        while i < n:
            nxt = lines[i]
            nst = nxt.strip()
            if is_block_start(nst, lines[i + 1] if i + 1 < n else ""):
                break
            buf.append(nst)
            i += 1
        out.append("<p>%s</p>" % inline(" ".join(buf)))

    return "\n".join(out)


def extract_first_h1(text: str):
    m = re.search(r"(?m)^#\s+(.+?)\s*$", text)
    if not m:
        return "", text
    title = inline(m.group(1))
    rest = text[: m.start()] + text[m.end():]
    return title, rest.strip()


# ---------------- 页面 ----------------
def render_section(key, fname, nav, name, role, thesis_fallback, color_key, avatar, tag):
    path = BASE / fname
    if not path.exists():
        body = '<p class="missing">⚠ 缺少文件：%s</p>' % html.escape(fname)
        thesis = thesis_fallback
    else:
        raw = path.read_text(encoding="utf-8", errors="replace")
        thesis, rest = extract_first_h1(raw)
        if not thesis:
            thesis = thesis_fallback
        body = md_to_html(rest)
    accent, soft = COLORS[color_key]
    return f"""
<section class="card" id="s-{key}" style="--accent:{accent};--soft:{soft}">
  <div class="person-head">
    <div class="avatar">{avatar}</div>
    <div class="person-meta">
      <div class="name-row">
        <span class="name">{name}</span>
        <span class="round-tag">{tag}</span>
      </div>
      <div class="role">{role}</div>
    </div>
  </div>
  <div class="thesis">{thesis}</div>
  <div class="md">{body}</div>
</section>
"""


def build():
    nav_chips = []
    cards = []
    for key, fname, name, role, thesis, ck, av, tag in SECTIONS:
        nav_chips.append(
            f'<a class="chip" href="#s-{key}" data-target="s-{key}">{name}</a>'
        )
        cards.append(render_section(key, fname, name, name, role, thesis, ck, av, tag))

    stats = [
        ("6", "位真实子 agent 串行交锋"),
        ("6", "项 P0 共识（主持人收敛）"),
        ("3", "个待杨帆拍板的焦点分歧"),
        ("762", "条在库标讯（最新公告 12-11）"),
        ("2108", "个成交单 · FY 净额 1310.34 万"),
        ("10", "张行动卡全部卡在授权墙"),
    ]
    stats_html = "".join(
        f'<div class="stat"><div class="num">{a}</div><div class="lab">{b}</div></div>'
        for a, b in stats
    )

    tpl = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"/>
<title>炒炒军团 × Night City 六视角圆桌 · 商机获客专题</title>
<style>
:root{
  --bg:#05080f; --ink:#d7deee; --ink-dim:#8b97b3; --line:rgba(148,178,255,.14);
  --card-grad:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.018));
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  line-height:1.75; font-size:14px;
  background-image:
    radial-gradient(900px 480px at 12% -8%, rgba(34,211,238,.12), transparent 60%),
    radial-gradient(820px 460px at 100% 0%, rgba(192,132,252,.12), transparent 55%),
    radial-gradient(700px 500px at 50% 110%, rgba(77,163,255,.10), transparent 60%);
  background-attachment:fixed;
}
.wrap{max-width:880px;margin:0 auto;padding:0 13px 90px}
/* HERO */
.hero{padding:30px 4px 14px}
.kicker{font-size:11.5px;letter-spacing:.22em;color:#67e8f9;text-transform:uppercase;margin-bottom:10px}
.hero h1{font-size:23px;line-height:1.35;margin:0 0 10px;color:#f4f8ff;font-weight:800;letter-spacing:.5px}
.hero .sub{color:var(--ink-dim);font-size:13px;margin:0 0 14px}
.notice{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0 6px}
.pill{font-size:11.5px;color:#aebbd6;border:1px solid var(--line);background:rgba(255,255,255,.03);
  padding:4px 9px;border-radius:999px}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:9px;margin-top:16px}
@media(min-width:640px){.stats{grid-template-columns:repeat(3,1fr)}.hero h1{font-size:28px}}
.stat{border:1px solid var(--line);background:var(--card-grad);border-radius:14px;padding:12px 13px}
.stat .num{font-size:21px;font-weight:800;color:#fff;line-height:1.2;
  background:linear-gradient(90deg,#7dd3fc,#c4b5fd);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.stat .lab{font-size:11.5px;color:var(--ink-dim);margin-top:3px}
/* NAV */
nav.tabs{position:sticky;top:0;z-index:50;margin:14px -13px 6px;padding:9px 13px;
  background:rgba(5,8,15,.86);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  border-bottom:1px solid var(--line)}
.tabs-in{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}
.tabs-in::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;font-size:12.5px;color:var(--ink-dim);text-decoration:none;
  border:1px solid var(--line);background:rgba(255,255,255,.03);padding:6px 13px;border-radius:999px;transition:.18s}
.chip.active{color:#04121a;background:linear-gradient(90deg,#67e8f9,#93c5fd);border-color:transparent;font-weight:700}
/* CARD */
.card{border:1px solid var(--line);background:var(--card-grad);border-radius:18px;
  margin:16px 0;overflow:hidden;box-shadow:0 18px 50px -28px rgba(0,0,0,.8)}
.person-head{display:flex;align-items:center;gap:12px;padding:15px 16px 12px;
  border-bottom:1px solid var(--line);
  background:linear-gradient(90deg,var(--soft),transparent 70%)}
.avatar{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;flex:0 0 auto;
  font-size:19px;font-weight:800;color:var(--accent);
  background:var(--soft);border:1px solid color-mix(in srgb,var(--accent) 45%,transparent)}
.person-meta{min-width:0;flex:1}
.name-row{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.name{font-size:16.5px;font-weight:800;color:#f6f9ff}
.round-tag{font-size:10.5px;letter-spacing:.12em;color:var(--accent);
  border:1px solid color-mix(in srgb,var(--accent) 40%,transparent);
  padding:2px 7px;border-radius:6px;background:var(--soft)}
.role{font-size:11.5px;color:var(--ink-dim);margin-top:2px}
.thesis{padding:11px 16px;font-size:13px;color:#eaf1ff;font-weight:600;line-height:1.7;
  border-bottom:1px dashed var(--line);background:rgba(0,0,0,.18)}
.thesis:empty{display:none}
.md{padding:15px 16px 18px;font-size:13.8px}
.md>:first-child{margin-top:0}
.md h1{font-size:17px;color:#fff;margin:20px 0 10px;line-height:1.45}
.md h2{font-size:15.5px;color:#fff;margin:22px 0 9px;padding-left:9px;border-left:3px solid var(--accent);line-height:1.5}
.md h3{font-size:14.3px;color:#eef3ff;margin:18px 0 7px}
.md h4{font-size:13.6px;color:#dbe4f7;margin:14px 0 6px}
.md p{margin:9px 0}
.md a{color:#7dd3fc;word-break:break-all}
.md strong{color:#fff;font-weight:700}
.md em{color:#cdd8f0}
.md ul,.md ol{margin:8px 0;padding-left:4px}
.li{display:flex;gap:8px;margin:6px 0;align-items:flex-start}
.li .mk{flex:0 0 auto;color:var(--accent);font-weight:700;min-width:18px;text-align:right;font-size:13px;line-height:1.75}
.li .lt{flex:1;min-width:0}
.md blockquote{margin:11px 0;padding:9px 13px;border-left:3px solid var(--accent);
  background:rgba(255,255,255,.035);border-radius:0 10px 10px 0;color:#b9c5de}
.md blockquote p{margin:5px 0}
.md code{font-family:ui-monospace,SFMono-Regular,Consolas,"Courier New",monospace;
  font-size:12.3px;background:rgba(125,211,252,.12);color:#bfe6ff;padding:1.5px 5px;border-radius:5px;
  word-break:break-all}
.md pre.codeblock{background:#070c18;border:1px solid var(--line);border-radius:11px;
  padding:12px 13px;overflow-x:auto;margin:12px 0}
.md pre.codeblock code{background:none;color:#cdd9f2;padding:0;font-size:12.3px;line-height:1.65;white-space:pre}
.table-wrap{overflow-x:auto;margin:12px -2px;border:1px solid var(--line);border-radius:11px;-webkit-overflow-scrolling:touch}
.md table{border-collapse:collapse;width:100%;font-size:12.6px;min-width:420px}
.md th,.md td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);
  padding:8px 10px;text-align:left;vertical-align:top}
.md th{background:rgba(125,211,252,.10);color:#eaf2ff;font-weight:700;white-space:nowrap}
.md tr:last-child td{border-bottom:none}
.md td:last-child,.md th:last-child{border-right:none}
.md hr{border:none;border-top:1px solid var(--line);margin:18px 0}
.missing{color:#fda4af}
footer{color:var(--ink-dim);font-size:11.5px;text-align:center;padding:26px 10px 0;line-height:1.8}
#toTop{position:fixed;right:16px;bottom:20px;width:42px;height:42px;border-radius:50%;
  border:1px solid var(--line);background:rgba(10,16,30,.9);color:#9fd8ff;font-size:18px;
  display:none;place-items:center;z-index:60;cursor:pointer;box-shadow:0 10px 30px rgba(0,0,0,.5)}
#toTop.show{display:grid}
@media(min-width:640px){.md{font-size:14.3px;padding:18px 22px 24px}.person-head{padding:17px 22px 14px}.thesis{padding:13px 22px}}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div class="kicker">NIGHT CITY · ROUNDTABLE 2026-12-15</div>
    <h1>炒炒军团 × Night City 中台<br/>六视角商机获客圆桌实录</h1>
    <p class="sub">罗永浩 · 花叔 · 张一鸣 · 土豆姐 · 马斯克 · 乔布斯，串行真实子 agent 交锋，主持人收敛。</p>
    <div class="notice">
      <span class="pill">按公开思维框架推演，非本人观点</span>
      <span class="pill">内部数据只读核查</span>
      <span class="pill">未外联 / 未报价 / 未改库</span>
      <span class="pill">阈值多为待校准初值</span>
    </div>
    <div class="stats">__STATS__</div>
  </header>

  <nav class="tabs"><div class="tabs-in">__CHIPS__</div></nav>

  <main>
    __CARDS__
  </main>

  <footer>
    本页由六名独立子 agent 串行发言与主持人收敛自动汇编；人物观点不代表真实人物本人。<br/>
    成交为 FY 口径（v37_orders，净 13,103,370.29 元），与 backend 月度 orders 口径不可混用；标讯/客户/行动卡为 2026-12-14～15 只读快照。<br/>
    生成于 2026-12-15 · 炒炒军团作战中台 work/roundtable_20261215
  </footer>
</div>
<button id="toTop" aria-label="回到顶部">↑</button>
<script>
(function(){
  var chips=[].slice.call(document.querySelectorAll('.chip'));
  var map={};chips.forEach(function(c){map[c.dataset.target]=c;});
  var secs=[].slice.call(document.querySelectorAll('section.card'));
  function onScroll(){
    var y=window.scrollY+120,current=null;
    secs.forEach(function(s){if(s.offsetTop<=y)current=s.id;});
    chips.forEach(function(c){c.classList.toggle('active',c.dataset.target===current);});
    var b=document.getElementById('toTop');
    b.classList.toggle('show',window.scrollY>600);
  }
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();
  document.getElementById('toTop').addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'});});
})();
</script>
</body>
</html>
"""
    page = (
        tpl.replace("__STATS__", stats_html)
        .replace("__CHIPS__", "".join(nav_chips))
        .replace("__CARDS__", "".join(cards))
    )
    OUT.write_text(page, encoding="utf-8")
    print("OK ->", OUT)
    print("size_bytes =", OUT.stat().st_size)
    expected_md = [fname for _, fname, *_ in SECTIONS] + ["00_接力协议.md"]
    for fname in expected_md:
        p = BASE / fname
        print(("FOUND " if p.exists() else "MISS  ") + fname + ((" %d chars" % len(p.read_text(encoding='utf-8',errors='replace'))) if p.exists() else ""))


if __name__ == "__main__":
    build()
