# -*- coding: utf-8 -*-
"""
G采通/商品库 公共模块（4个业务技能共用）
依赖: pip install requests openpyxl pillow
"""
import hashlib, json, os, re, sys, time
from datetime import datetime

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_ROOT = os.path.dirname(HERE)


def load_config():
    """加载配置：优先 业务技能包/config.json，否则 config.example.json"""
    for name in ("config.json", "config.example.json"):
        p = os.path.join(PKG_ROOT, name)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                return json.load(f)
    raise SystemExit("找不到 config.json，请复制 config.example.json 并填写账号")


# 模板里的示例值，视为未填写
PLACEHOLDERS = {"", "你的名字", "你的账号", "你的密码", "账号", "密码",
                "商品库账号", "G采通账号", "BI账号", "your name",
                "your account", "your password"}


def _is_placeholder(v):
    return v is None or str(v).strip() in PLACEHOLDERS


def _ask(label, secret=False):
    # 非交互环境（定时任务/管道）不阻塞，返回空，由后续登录步骤报错提示去填 config.json
    if not sys.stdin.isatty():
        return ""
    try:
        if secret:
            import getpass
            return getpass.getpass(label).strip()
        return input(label).strip()
    except EOFError:
        return ""


def ensure_config():
    """首次运行/占位未填时交互询问业务员名与账号密码；占位未填则不写空配置、直接报错。"""
    cfg = load_config()
    changed = False

    name = cfg.get("my_name", "")
    if _is_placeholder(name):
        name = _ask("请输入你的业务员姓名（用于归属判定，可留空）: ")
        cfg["my_name"] = name
        changed = True

    accounts = cfg.get("accounts") or {}
    for which, acct in accounts.items():
        if not isinstance(acct, dict):
            continue
        if _is_placeholder(acct.get("user")):
            acct["user"] = _ask(f"请输入 {which} 账号: ")
            changed = True
        if _is_placeholder(acct.get("pwd")):
            acct["pwd"] = _ask(f"请输入 {which} 密码: ", secret=True)
            changed = True

    # 仍有占位账号：先报错，不把空账号写进 config.json
    for which, acct in accounts.items():
        if isinstance(acct, dict) and (_is_placeholder(acct.get("user")) or _is_placeholder(acct.get("pwd"))):
            raise SystemExit(f"账号未填写：请在 {PKG_ROOT}\\config.json 填入 {which} 的账号与密码（或在交互终端首次运行按提示输入）")

    if changed:
        cfg_path = os.path.join(PKG_ROOT, "config.json")
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        print("已写入本地 config.json（含账号密码，勿随包分发）")
    return cfg


CFG = ensure_config()
MY_NAME = CFG.get("my_name", "")
# 脚本目录优先级：config.scripts_dir > 本文件所在目录（SKILL 装到别处时用 config 指回来）
SCRIPTS_DIR = CFG.get("scripts_dir") or os.path.dirname(os.path.abspath(__file__))
MANAGE = "https://g3-manage.tlwok.com"
CUSTOMER = "https://g3.tlwok.com"
PASSPORT = "https://passport.tlwok.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")
SESS_FILE = os.path.join(PKG_ROOT, ".session.json")

# 店铺排序优先级：从 config.json 的 shop_priority 读取，默认空（不认店铺则按原顺序排列）
SHOP_ORDER = CFG.get("shop_priority") or []


def md5(s):
    return hashlib.md5(s.encode()).hexdigest()


# ---------------------------------------------------------------- session
class Session:
    """带缓存 cookie 的 requests 会话，G采通后台 + 商品库 共用 CAS 登录"""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.cookies_cache = {}
        if os.path.exists(SESS_FILE):
            try:
                self.cookies_cache = json.load(open(SESS_FILE, encoding="utf-8"))
            except Exception:
                pass

    def _apply(self, host):
        for k, v in self.cookies_cache.get(host, {}).items():
            self.s.cookies.set(k, v, domain=host)

    def _save(self):
        d = {}
        for c in self.s.cookies:
            d.setdefault(c.domain, {})[c.name] = c.value
        self.cookies_cache.update(d)
        json.dump(self.cookies_cache, open(SESS_FILE, "w", encoding="utf-8"), ensure_ascii=False)

    def login_manage(self, user, pwd):
        """登录 G采通后台(g3-manage)：优先用后台自身登录接口，CAS 兜底"""
        s = self.s
        try:
            r = s.post(MANAGE + "/api/manage/admin/login",
                       data={"name": user, "password": md5(pwd)},
                       headers={"Referer": MANAGE + "/#/admin/Login",
                                "X-Requested-With": "XMLHttpRequest",
                                "Accept": "application/json, text/plain, */*"}, timeout=30)
            j = r.json()
            if j.get("success"):
                self._save()
                return self._check(MANAGE, "/apinew/reportOrder/getTotal")
        except Exception:
            pass
        # 兜底：CAS（部分环境 checkCAticket 跳内网，公网不可用）
        self._cas_login(user, pwd, MANAGE + "/")
        return self._check(MANAGE, "/apinew/reportOrder/getTotal")

    def login_customer(self, user, pwd):
        """登录 商品库(g3.tlwok.com)"""
        self._cas_login(user, pwd, CUSTOMER + "/")
        return self._check(CUSTOMER, "/apinew/jd/item/getPage?pageNo=1&pageSize=1")

    def _cas_login(self, user, pwd, return_url):
        s = self.s
        ret_enc = __import__("urllib.parse", fromlist=["quote"]).quote(return_url, safe="")
        page = s.get(f"{PASSPORT}/cas?ReturnUrl={ret_enc}", timeout=30).text
        hid = lambda i: (re.search(r'id="%s"[^>]*>([^<]*)<' % i, page) or [None, ""])[1].strip()
        uuid, secuuid, returl = hid("uuid"), hid("secuuid"), hid("returnurl") or return_url
        pwd_md5 = md5(pwd)
        data = {"pin": user, "password": pwd_md5, "code": "", "autosign": None,
                "uuid": uuid, "secuuid": secuuid,
                "secstr": md5(user + "_" + pwd_md5 + "_" + secuuid), "retUrl": returl}
        r = s.post(f"{PASSPORT}/login/submit", data={"json": json.dumps(data, ensure_ascii=False, separators=(",", ":"))},
                   headers={"Referer": f"{PASSPORT}/cas", "X-Requested-With": "XMLHttpRequest",
                            "Accept": "application/json, text/javascript, */*; q=0.01"}, timeout=30)
        resp = r.json()
        if resp.get("status") != "success":
            raise SystemExit(f"CAS登录失败: {json.dumps(resp, ensure_ascii=False)[:300]}")
        tk = resp["tk"]
        chk = resp["checkUrl"]
        if chk.startswith("//"):
            chk = "https:" + chk
        elif chk.startswith("/"):
            chk = PASSPORT.rsplit("/", 1)[0] + chk
        chk_url = chk + ("&" if "?" in chk else "?") + "ReturnUrl=" + ret_enc + "&tk=" + tk
        # 服务端 checkUrl 常是内网后端主机名，外网解析不到；
        # 另外它还会 302 到内网地址，所以一律不跟随跳转，失败就换对外域名重试同一条路径
        from urllib.parse import urlsplit
        u = urlsplit(chk)
        base_u = urlsplit(return_url if return_url.startswith("http") else "https:" + return_url)
        chk_url2 = f"{base_u.scheme}://{base_u.netloc}{u.path}" + (f"?{u.query}" if u.query else "")
        for url in (chk_url, chk_url2):
            try:
                s.get(url, timeout=30, allow_redirects=False)
                break
            except Exception:
                continue
        try:
            s.get(f"{PASSPORT}/cas?ReturnUrl={ret_enc}", timeout=30, allow_redirects=False)  # 回跳种 cookie
        except Exception:
            pass
        self._save()

    def _check(self, base, path):
        r = self.s.get(base + path, headers={"Referer": base + "/",
                                             "Accept": "application/json, text/plain, */*"}, timeout=30)
        try:
            j = r.json()
        except Exception:
            raise SystemExit(f"登录后接口无JSON返回(可能未登录): {r.text[:200]}")
        if j.get("code") not in (0, 200, "0", "200", None) and not j.get("result"):
            raise SystemExit(f"接口返回异常: {json.dumps(j, ensure_ascii=False)[:300]}")
        return j

    def get_json(self, base, path, params=None):
        r = self.s.get(base + path, params=params,
                       headers={"Referer": base + "/", "Accept": "application/json, text/plain, */*"},
                       timeout=60)
        try:
            return r.json()
        except Exception:
            raise SystemExit(f"接口非JSON({r.status_code}): {r.text[:200]}  ← 可能登录过期，请重试")


def get_session(which="manage"):
    """自动登录并返回 (Session, api函数)"""
    acct = CFG["accounts"][which]
    sess = Session()
    sess._apply("g3-manage.tlwok.com" if which == "manage" else "g3.tlwok.com")
    base = MANAGE if which == "manage" else CUSTOMER
    fn = sess.login_manage if which == "manage" else sess.login_customer
    # 1) 先用缓存 cookie 直接试接口（避免频繁登录触发风控/锁号）
    if sess.cookies_cache:
        try:
            sess._check(base, "/apinew/manage/ItemsReportOrder/pageList?pageNo=1&pageSize=1"
                        if which == "manage" else "/apinew/jd/item/getPage?pageNo=1&pageSize=1")
            return sess, (lambda path, params=None: sess.get_json(base, path, params))
        except SystemExit:
            pass
    # 2) 走 CAS 登录
    try:
        fn(acct["user"], acct["pwd"])
    except SystemExit as e:
        # 二次尝试：清缓存重新登录
        sess.cookies_cache = {}
        sess.s.cookies.clear()
        fn(acct["user"], acct["pwd"])
    return sess, (lambda path, params=None: sess.get_json(base, path, params))


# ---------------------------------------------------------------- 报备查询（技能1）
def query_report(api, sku=None, code=None, page_size=50):
    """查询京东报备单，返回 list"""
    params = {"pageNo": 1, "pageSize": page_size}
    if sku:
        params["wareId"] = sku
    if code:
        params["declarationCode"] = code
    j = api("/apinew/manage/ItemsReportOrder/pageList", params)
    r = j.get("result") or {}
    return r.get("list") or r.get("records") or []


def query_owner_by_company(api, company):
    """按 SI 公司名称反查其归属业务员（用户管理-主账号）"""
    if not company:
        return None
    for path in ("/apinew/manage/serviceProviderManage/pageList",
                 "/api/manage/serviceProviderManage/pageList"):
        try:
            j = api(path, {"pageNo": 1, "pageSize": 10, "companyName": company})
            r = j.get("result") or {}
            lst = r.get("list") or r.get("records") or []
            for x in lst:
                if x.get("companyName") == company or company in (x.get("companyName") or ""):
                    return x.get("salesPersonName") or x.get("salesPerson") or None
        except SystemExit:
            continue
    return None


# ---------------------------------------------------------------- 借用判定
def classify(records, my_name):
    """按规则分类报备记录。返回 dict(ok/borrowed/warning/no_record, ...)"""
    mine, others, my_borrow = [], [], []
    for r in records:
        sp = (r.get("siSalesPersonName") or "").strip()
        code = (r.get("declarationCode") or "")
        is_djy = code.startswith("JDJY")
        if is_djy:
            if sp == my_name:
                my_borrow.append(r)
            continue
        if sp == my_name:
            mine.append(r)
        else:
            others.append(r)
    borrowed = bool(my_borrow)
    if mine:
        return {"status": "ok", "owner": my_name, "borrowed": borrowed, "mine": mine,
                "my_borrow": my_borrow, "others": others}
    if not records:
        return {"status": "no_record", "owner": None, "borrowed": False, "mine": [],
                "my_borrow": [], "others": []}
    owner = (others[0].get("siSalesPersonName") or "").strip() if others else None
    if borrowed:
        return {"status": "ok_borrow", "owner": owner, "borrowed": True, "mine": [],
                "my_borrow": my_borrow, "others": others}
    return {"status": "warning", "owner": owner, "borrowed": False, "mine": [],
            "my_borrow": my_borrow, "others": others}


def summarize_sku(api, sku, my_name=MY_NAME, owner_lookup=True):
    """技能1 核心：完整汇总一个 SKU 的归属与借用情况"""
    recs = query_report(api, sku=sku)
    c = classify(recs, my_name)
    si_name = None
    for r in (c["mine"] or c["others"] or c["my_borrow"]):
        si_name = r.get("siCompanyName") or r.get("siUserNameWithItem")
        if si_name:
            break
    owner = c["owner"]
    if owner_lookup and si_name and owner != my_name and c["status"] != "ok":
        try:
            o2 = query_owner_by_company(api, si_name)
            if o2:
                owner = o2
        except Exception:
            pass
    jd_total = len([r for r in recs if not (r.get("declarationCode") or "").startswith("JDJY")])
    return {
        "sku": sku,
        "records": recs,
        "jd_total": jd_total,
        "owner": owner,
        "si": si_name,
        "shop": next((r.get("platformShopName") for r in recs if r.get("platformShopName")), None),
        "price": next((r.get("netPrice") for r in recs if r.get("netPrice")), None),
        "yf_djy": c["borrowed"],
        "status": c["status"],
        "detail": c,
    }
