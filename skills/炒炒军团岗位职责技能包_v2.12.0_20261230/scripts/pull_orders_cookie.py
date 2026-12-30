#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pull_orders_cookie.py — G采通后台订单只读拉取（cookie 直连会话）

用途:
    从 G采通后台（g3-manage.tlwok.com）用本机已存账号做 MD5 登录，建立 cookie 会话后，
    只读拉取 JW 军网销售订单与 JD 京东平台订单，按本地（北京时间）日期过滤后落盘 JSON。

依赖:
    仅 Python 标准库（urllib / http.cookiejar / hashlib / json / argparse /
    datetime / ssl / urllib.parse），不依赖 requests / playwright / selenium。

账号来源（红线）:
    凭据仅从本技能 config/account.json 读取（site / username / password）；
    脚本内不写死任何账号密码，不在 stdout、日志、异常栈中打印密码、token、cookie 值。

只读红线:
    只调用「登录、JW 销售订单列表、JD 京东订单列表」三类只读接口；
    不调用确认 / 分配 / 售后 / 取消 / 改库存等任何写接口；
    不重试密码、不自动改账号、不抓取收货地址 / 电话 / 联系人等隐私字段落盘。

用法:
    python pull_orders_cookie.py --start 2026-12-12 --end 2026-12-15 --out orders.json
    python pull_orders_cookie.py --start 2026-12-14 --end 2026-12-14 --dry-run
    python pull_orders_cookie.py --start 2026-12-12 --end 2026-12-15 --out orders.json \
        --page-size 100 --salesperson-id 110

参数:
    --start YYYY-MM-DD   起始日期（含，北京时间）
    --end   YYYY-MM-DD   截止日期（含，北京时间）
    --out  <path>        结果 JSON 落盘路径；dry-run 时不写文件
    --page-size <n>      分页大小，默认 100（200 在本后台偶发提前空页）
    --salesperson-id <n> 业务员 ID，默认 110（杨帆，参照值，以后台业务员接口实际为准）
    --dry-run            只登录、拉取并在终端打印摘要，不写结果文件
"""

import argparse
import hashlib
import http.cookiejar
import json
import os
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# 常量与异常
# ---------------------------------------------------------------------------

CONFIG_REL = os.path.join("..", "config", "account.json")
LOGIN_PATH = "/api/manage/admin/login"
JW_LIST_PATH = "/apinew/manage/order/pageList"
JD_LIST_PATH = "/api/manage/order/queryJdpOrderData"
BJT = timezone(timedelta(hours=8))
DEFAULT_PAGE_SIZE = 100
DEFAULT_SALES_ID = 110
HTTP_TIMEOUT = 30
MAX_RETRY = 1  # 仅对网络读超时 / 5xx 重试一次；不重试密码


class G3Error(RuntimeError):
    """带错误码的后台错误，文案不含敏感信息。"""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class G3AuthError(G3Error):
    pass


# ---------------------------------------------------------------------------
# 客户端
# ---------------------------------------------------------------------------


class G3OrderClient:
    def __init__(self, config_path, salesperson_id=DEFAULT_SALES_ID, page_size=DEFAULT_PAGE_SIZE):
        self.config_path = config_path
        self.salesperson_id = salesperson_id
        self.page_size = page_size
        self._cfg = self._load_config()
        self.base = self._cfg["site"].rstrip("/")
        self._ctx = ssl.create_default_context()
        self._jar = http.cookiejar.CookieJar()
        self._opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self._jar),
            urllib.request.HTTPSHandler(context=self._ctx),
        )
        self._opener.addheaders = [("User-Agent", "Mozilla/5.0")]

    # -- 配置 --
    def _load_config(self):
        if not os.path.isfile(self.config_path):
            raise G3Error("CONFIG_MISSING", "账号配置文件不存在: %s" % self.config_path)
        with open(self.config_path, encoding="utf-8") as f:
            cfg = json.load(f)
        for key in ("site", "username", "password"):
            if not str(cfg.get(key, "")).strip():
                raise G3Error("CONFIG_INVALID", "账号配置缺字段: %s" % key)
        return cfg

    # -- 底层请求（不打印任何敏感头） --
    def _request(self, path, method="GET", body=None, ctype=None):
        data = None
        headers = {"User-Agent": "Mozilla/5.0"}
        if body is not None:
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            headers["Content-Type"] = ctype
        url = self.base + path
        last_err = None
        for attempt in range(MAX_RETRY + 1):
            try:
                req = urllib.request.Request(url, data=data, method=method, headers=headers)
                with self._opener.open(req, timeout=HTTP_TIMEOUT) as resp:
                    return resp.status, resp.read()
            except urllib.error.HTTPError as e:
                if e.code >= 500 and attempt < MAX_RETRY:
                    last_err = e
                    continue
                return e.code, e.read()
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                last_err = e
                if attempt < MAX_RETRY:
                    continue
                raise G3Error("NETWORK", "网络请求失败: %s" % type(e).__name__) from e
        raise G3Error("NETWORK", "网络请求失败: %s" % type(last_err).__name__)

    # -- 登录（MD5 密码，cookie 会话） --
    def login(self):
        form = urllib.parse.urlencode({
            "name": self._cfg["username"],
            "password": hashlib.md5(self._cfg["password"].encode("utf-8")).hexdigest(),
        })
        _, body = self._request(LOGIN_PATH, "POST", form,
                               "application/x-www-form-urlencoded")
        try:
            j = json.loads(body.decode("utf-8", "replace"))
        except json.JSONDecodeError as e:
            raise G3AuthError("LOGIN_BAD_RESP", "登录响应解析失败") from e
        if not j.get("success"):
            raise G3AuthError(j.get("code") or "LOGIN_FAIL",
                              "登录失败: %s" % (j.get("desc") or "用户名或密码错误"))

    # -- JW 销售订单分页 --
    def _jw_page(self, page):
        path = ("%s?pageNum=%d&pageSize=%d&salespersonId=%d"
                % (JW_LIST_PATH, page, self.page_size, self.salesperson_id))
        _, body = self._request(path, "GET")
        j = json.loads(body.decode("utf-8", "replace"))
        if j.get("code") == "00001":
            raise G3AuthError("NO_SESSION", "会话未登录（00001），请重新登录")
        if not j.get("success", True) and j.get("code"):
            raise G3Error(j.get("code"), "JW 列表接口返回错误: %s" % j.get("desc"))
        if j.get("success") is False:
            raise G3Error("LIST_FAILED", "订单接口未返回有效列表")
        result = j.get("result") or {}
        return result.get("total"), result.get("list") or []

    # -- JD 京东订单分页 --
    def _jd_page(self, page):
        payload = json.dumps({
            "salesPersonId": self.salesperson_id,
            "pageNum": page,
            "pageSize": self.page_size,
        }).encode("utf-8")
        _, body = self._request(JD_LIST_PATH, "POST", payload, "application/json")
        j = json.loads(body.decode("utf-8", "replace"))
        if j.get("code") == "00001":
            raise G3AuthError("NO_SESSION", "会话未登录（00001），请重新登录")
        if j.get("success") is False:
            raise G3Error("LIST_FAILED", "订单接口未返回有效列表")
        result = j.get("result") or {}
        return result.get("total"), result.get("jdPtradeOrders") or []

    # -- 分页拉全 --
    def _paginate(self, page_fn):
        """按偏移核覆盖。每页独立重试，缺页按半页重取，整批不齐禁止输出。"""
        size = self.page_size
        if not isinstance(size, int) or size < 1:
            raise G3Error("PAGE_SIZE", "分页大小无效")
        total = None
        rows, seen = [], set()

        def fetch(page, width):
            nonlocal total
            self.page_size = width
            start = (page-1)*width
            for _ in range(2):
                reported, data = page_fn(page)
                if reported is None or not isinstance(data, list):
                    continue
                if not str(reported).isdigit():
                    raise G3Error("PAGE_TOTAL", "总行数格式异常")
                n = int(reported)
                if total is None:
                    total = n
                if total != n:
                    if not n and not data:
                        continue
                    raise G3Error("PAGE_DRIFT", "翻页时总数变化，需重新获取同批次")
                if len(data)==min(width,total-start):
                    return data
            return None

        try:
            page = 1
            while total is None or len(rows)<total:
                chunk = fetch(page,size)
                if chunk is None and total is not None and size%2==0:
                    chunk = []
                    half = size//2
                    for sub in (2*page-1,2*page):
                        if (sub-1)*half >= total:
                            break
                        part = fetch(sub,half)
                        if part is None:
                            raise G3Error("PAGE_GAP", f"缺第{sub}页（每页{half}行），保留上次结果")
                        chunk.extend(part)
                if chunk is None or total is None or (not chunk and total):
                    raise G3Error("PAGE_GAP", f"第{page}页不完整，保留上次结果")
                if len(chunk)>1:
                    signature = json.dumps(chunk,sort_keys=True,ensure_ascii=False)
                    if signature in seen:
                        raise G3Error("PAGE_REPEAT","检测到整页重复，暂停回填")
                    seen.add(signature)
                rows.extend(chunk)
                page += 1
            if total != len(rows):
                raise G3Error("PAGE_GAP", "扫描条数不平")
            return total,len(rows),rows
        finally:
            self.page_size = size

    # -- 时间口径 --
    @staticmethod
    def _jd_bjt(record):
        """JD orderTime 为 UTC ISO（带 +00:00），转北京时间；返回 datetime(Beijing)。"""
        raw = record.get("orderTime")
        if not raw:
            return None
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(BJT)

    # -- 归一化（不输出隐私字段） --
    @staticmethod
    def _norm_jw(r):
        return {
            "id": r.get("id"),
            "orderCode": r.get("targetOrderCode"),
            "project": r.get("projectName"),
            "price": r.get("orderPrice"),
            "orderTime": r.get("orderTime"),
            "sales": r.get("salesperson"),
            "platform": r.get("targetPlatformName"),
            "sourceType": r.get("sourceType"),
        }

    @staticmethod
    def _norm_jd(r):
        dt = G3OrderClient._jd_bjt(r)
        return {
            "jdOrderId": r.get("jdOrderId"),
            "project": r.get("projectName"),
            "shop": r.get("shopName"),
            "price": r.get("orderPrice"),
            "orderTimeBJT": dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None,
            "orderTimeBJTDate": dt.strftime("%Y-%m-%d") if dt else None,
            "sales": r.get("salesPersonName"),
            "serverCompany": r.get("serverCompanyName"),
            "server": r.get("serverName"),
        }

    # -- 主拉取 --
    def pull(self, start_date, end_date):
        jw_total, jw_scanned, jw_rows = self._paginate(self._jw_page)
        jd_total, jd_scanned, jd_rows = self._paginate(self._jd_page)

        jw_orders, jd_orders = [], []
        for r in jw_rows:
            order_time = r.get("orderTime") or ""
            d = order_time[:10]
            if start_date <= d <= end_date:
                jw_orders.append(self._norm_jw(r))
        for r in jd_rows:
            dt = self._jd_bjt(r)
            d = dt.strftime("%Y-%m-%d") if dt else ""
            if start_date <= d <= end_date:
                jd_orders.append(self._norm_jd(r))

        return {
            "pulled_at": datetime.now(BJT).strftime("%Y-%m-%d %H:%M:%S"),
            "salespersonId": self.salesperson_id,
            "range": [start_date, end_date],
            "jw_total_scanned": jw_scanned,
            "jd_total_scanned": jd_scanned,
            "jw_api_total": jw_total,
            "jd_api_total": jd_total,
            "jw_orders": jw_orders,
            "jd_orders": jd_orders,
        }


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------


def main(argv=None):
    ap = argparse.ArgumentParser(description="G采通后台订单只读拉取（cookie 直连）")
    ap.add_argument("--start", required=True, help="起始日期 YYYY-MM-DD（含，北京时间）")
    ap.add_argument("--end", required=True, help="截止日期 YYYY-MM-DD（含，北京时间）")
    ap.add_argument("--out", help="结果 JSON 落盘路径")
    ap.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE, help="分页大小，默认 100")
    ap.add_argument("--salesperson-id", type=int, default=DEFAULT_SALES_ID, help="业务员 ID，默认 110")
    ap.add_argument("--dry-run", action="store_true", help="不写结果文件，仅终端打印摘要")
    args = ap.parse_args(argv)

    # 校验日期格式（不做时间推算，避免口径漂移）
    for d in (args.start, args.end):
        datetime.strptime(d, "%Y-%m-%d")
    if args.start > args.end:
        raise G3Error("DATE_RANGE", "起始日期不能晚于截止日期")

    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG_REL)
    client = G3OrderClient(cfg_path, salesperson_id=args.salesperson_id,
                           page_size=args.page_size)
    client.login()
    result = client.pull(args.start, args.end)

    summary = {
        "range": result["range"],
        "jw_api_total": result["jw_api_total"],
        "jd_api_total": result["jd_api_total"],
        "jw_scanned": result["jw_total_scanned"],
        "jd_scanned": result["jd_total_scanned"],
        "jw_matched": len(result["jw_orders"]),
        "jd_matched": len(result["jd_orders"]),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    if args.dry_run:
        return 0
    if not args.out:
        raise G3Error("NO_OUT", "非 dry-run 模式必须用 --out 指定结果文件路径")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("结果已写入: %s" % args.out)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except G3Error as e:
        print("【%s】%s" % (e.code, e), file=sys.stderr)
        sys.exit(2)
