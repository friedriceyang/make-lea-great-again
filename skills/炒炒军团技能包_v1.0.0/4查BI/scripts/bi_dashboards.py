# -*- coding: utf-8 -*-
"""技能3：BI 数据看板截图（OurwayBI）—— 独立版，无外部依赖
用法: python bi_dashboards.py [--which spl05|sa00|all] [--prev]
  默认两张：SPL05 业务员数据看板 + SA00(当月) 销售事业部看板
  --prev  额外截 SA00(上月)
流程: 用 .bi_state.json 登录态（失效则用 config.json 账号重登）
      → 首页「搜索 报表」→ 点菜单 → 报表以 iframe(/design?fid=) 加载 → 另开页全页截图
输出: output/BI_<看板名>_<日期>.png
"""
import os, sys, json
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
try:
    import mlga_data
except Exception:
    mlga_data = None
from datetime import datetime
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFG = {}
for name in ("config.json", "config.example.json"):
    p = os.path.join(ROOT, name)
    if os.path.exists(p):
        CFG = json.load(open(p, encoding="utf-8")); break
BI = CFG.get("bi", {})
BASE = BI.get("url", "http://bi.tzpaper.com:8088")
USER, PWD = BI.get("user", ""), BI.get("pwd", "")
STATE = os.path.join(ROOT, ".bi_state.json")
OUT_DIR = CFG.get("out_dir") or (mlga_data.out_dir("4查BI") if mlga_data else os.path.join(ROOT, "output"))

BOARDS = {
    "spl05":     {"kw": "SPL05", "match": "SPL05-业务员维度", "name": "业务员数据看板", "board": "spl05"},
    "sa00":      {"kw": "00",    "match": "SA00-(当月)",     "name": "销售事业部看板(当月)", "board": "sa00"},
    "sa00_prev": {"kw": "00",    "match": "SA00-(上月)",     "name": "销售事业部看板(上月)", "board": "sa00"},
}


def _logged_in(pg):
    pg.goto(BASE + "/chart?fisHomePage=true", timeout=60000)
    pg.wait_for_timeout(3000)
    return "login" not in pg.url


def _login(pg):
    pg.get_by_placeholder("用户名").fill(USER)
    pg.get_by_placeholder("密码").fill(PWD)
    pg.get_by_text("登 录").click()
    pg.wait_for_timeout(6000)
    if "login" in pg.url:
        raise SystemExit("BI 登录失败，检查 config.json → bi 账号")


def auto_mark(path, board):
    """按 config/annotate_presets.json → defaults 自动加黄框；失败不影响出图。"""
    if not board:
        return None
    try:
        sys.path.insert(0, HERE)
        import annotate_bi as ann
        presets = ann.load_presets()
        targets = (presets.get("defaults") or {}).get(board) or []
        if not targets:
            return None
        return ann.draw_boxes(path, presets, ["%s:%s" % (board, t) for t in targets])
    except SystemExit as e:
        print("标注跳过（坐标预设不匹配）:", e)
    except Exception as e:
        print("标注失败:", e)
    return None


def capture(which=("spl05", "sa00"), wait=15000):
    os.makedirs(OUT_DIR, exist_ok=True)
    outs = []
    with sync_playwright() as p:
        b = None
        for _ch in ("chromium", "chrome", "msedge"):
            try:
                b = p.chromium.launch(channel=_ch, headless=True)
                print("浏览器:", _ch)
                break
            except Exception as _e:
                print("浏览器不可用 %s: %s" % (_ch, str(_e).splitlines()[0]))
        if b is None:
            raise SystemExit("无可用浏览器内核")
        ctx_args = {"viewport": {"width": 1920, "height": 1080}, "locale": "zh-CN"}
        if os.path.exists(STATE):
            ctx_args["storage_state"] = STATE
        ctx = b.new_context(**ctx_args)
        pg = ctx.new_page()
        if not _logged_in(pg):
            _login(pg)
            ctx.storage_state(path=STATE)
        for key in which:
            bd = BOARDS[key]
            pg.goto(BASE + "/chart?fisHomePage=true", timeout=60000); pg.wait_for_timeout(3000)
            box = pg.get_by_placeholder("搜索 报表"); box.click(); box.fill(bd["kw"]); box.press("Enter")
            pg.wait_for_timeout(3500)
            li = pg.locator("li.ant-menu-item", has_text=bd["match"]).first
            if li.count() == 0:
                raise SystemExit(f"BI 未找到报表 {bd['match']}")
            li.click()
            frame = None
            for _ in range(40):
                pg.wait_for_timeout(1000)
                for f in pg.frames:
                    if "/design" in f.url:
                        frame = f; break
                if frame: break
            if not frame:
                raise SystemExit("报表 iframe 未加载（可能登录态失效）")
            frame.wait_for_timeout(wait)
            d = ctx.new_page()
            d.goto(frame.url, timeout=60000)
            d.wait_for_timeout(wait)
            h = d.evaluate("""()=>{let bh=0;document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e);
                if((s.overflowY=='auto'||s.overflowY=='scroll')&&e.scrollHeight>bh)bh=e.scrollHeight});return bh}""")
            H = max(1080, min(int(h or 1080) + 40, 6000))
            d.set_viewport_size({"width": 1920, "height": H})
            d.wait_for_timeout(2500)
            path = os.path.join(OUT_DIR, f"BI_{bd['name']}_{datetime.now():%Y%m%d_%H%M}.png")
            d.screenshot(path=path, full_page=True)
            print("截图:", path)
            marked = auto_mark(path, bd.get("board"))
            outs.append(marked or path)
            if marked:
                print("标注:", marked)
            d.close()
        ctx.storage_state(path=STATE)
        b.close()
    return outs


if __name__ == "__main__":
    args = sys.argv[1:]
    which = ("spl05", "sa00")
    if "--which" in args:
        which = tuple(args[args.index("--which") + 1].split(","))
    if "--prev" in args:
        which = which + ("sa00_prev",)
    capture(which)
