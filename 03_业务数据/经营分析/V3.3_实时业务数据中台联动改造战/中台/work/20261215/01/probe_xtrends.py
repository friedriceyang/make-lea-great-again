#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读探针：逐个探 RSSHub 公共实例 X 趋势路由，记录实际 HTTP 状态/报错，供阻断说明留证。"""
import sys
import time

sys.path.insert(0, r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\01\pylibs')
import requests

INSTANCES = [
    'rsshub.rssforever.com', 'hub.slarker.me', 'rsshub.rss.tips',
    'rsshub.ktachibana.party', 'rss.wudifeixue.com', 'rsshub.app',
]
PROXIES = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) mlga-sales-grid'}

for host in INSTANCES:
    url = 'https://%s/twitter/trends/1' % host
    try:
        r = requests.get(url, headers=UA, proxies=PROXIES, timeout=15)
        print('%s -> HTTP %s, len=%d' % (host, r.status_code, len(r.text)))
    except Exception as e:
        print('%s -> ERR %r' % (host, e))
    time.sleep(0.5)
