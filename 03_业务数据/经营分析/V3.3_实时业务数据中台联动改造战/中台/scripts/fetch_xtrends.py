#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""01杨炒面 · X(Twitter) 热帖采集：预留框架，取 X 热门话题/帖文前 20 条写入 nightcity/data/xtrends.json。

口径纪律：
- 仅采集公开可访问内容；X 官方需登录态 auth_token cookie 或开发者 API key，本机未授权不回写。
- 第三方 Nitter 舰队 2026-10 已整体下线；RSSHub 公共实例 X 路由多为 503/关闭。
- 通道不可用时 items 留空，note 记录阻断原因；不编造话题、不估算热度。
- 本脚本只读公开网络、只写本地 xtrends.json，不回写业务库。

复跑：python scripts/fetch_xtrends.py
"""
import json
import os
import re
import time
from datetime import datetime

import requests

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
OUT = os.path.join(ROOT, r'nightcity\data\xtrends.json')
TOP_N = 20
PROXIES = {'http': 'http://127.0.0.1:10808', 'https': 'http://127.0.0.1:10808'}
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) mlga-sales-grid'}

# RSSHub 公共实例（X 趋势路由 /twitter/trends/:woeid）；实例在线也可能需鉴权
INSTANCES = [
    'rsshub.rssforever.com', 'hub.slarker.me', 'rsshub.rss.tips',
    'rsshub.ktachibana.party', 'rss.wudifeixue.com', 'rsshub.app',
]

BLOCK_NOTE = ('X(Twitter) 热帖采集阻断：官方 web/API 需登录态 auth_token cookie 或开发者付费 API key，'
               '本机无凭据；第三方 Nitter 舰队 2026-10 已随项目下线公告整体失效；RSSHub 公共实例 X 趋势路由 503 关闭。'
               '待授权凭据接入后回填前 20 条，当前无数据，不代表 X 无热门内容。')


def _get(url, timeout=15):
    r = requests.get(url, headers=UA, proxies=PROXIES, timeout=timeout)
    r.raise_for_status()
    return r.text


def _parse_rss(xml):
    items = []
    blocks = re.findall(r'<item>(.*?)</item>', xml, re.S)
    for blk in blocks[:TOP_N]:
        t = re.search(r'<title>(.*?)</title>', blk, re.S)
        l = re.search(r'<link>(.*?)</link>', blk, re.S)
        d = re.search(r'<description>(.*?)</description>', blk, re.S)
        title = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', t.group(1)).strip() if t else ''
        link = l.group(1).strip() if l else ''
        desc = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', d.group(1)).strip() if d else ''
        if title:
            items.append({'title': title, 'url': link, 'desc': desc, 'heat': 0})
    return items


def main():
    items, source = [], ''
    last_err = ''
    for host in INSTANCES:
        try:
            xml = _get(f'https://{host}/twitter/trends/1')
            items = _parse_rss(xml)
            if items:
                source = f'rsshub:{host}'
                break
        except Exception as e:  # 实例不可用/503/鉴权失败则换下一个
            last_err = repr(e)[:120]
            time.sleep(0.5)

    payload = {
        'fetched_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S') if items else '',
        'source': source or 'x-twitter-trends',
        'note': ('RSSHub 实例公开趋势榜，热度字段暂缺。' if items else BLOCK_NOTE),
        'items': items[:TOP_N],
    }
    if not items:
        payload['last_error'] = last_err
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print('xtrends items:', len(items), '| source:', source or 'blocked', '| ->', OUT)


if __name__ == '__main__':
    main()
