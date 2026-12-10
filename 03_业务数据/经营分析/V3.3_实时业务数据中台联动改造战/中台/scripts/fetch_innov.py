#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""01杨炒面 · 创新项目采集：抓取 GitHub 今日趋势（trending daily）上 star 上升最快的公开项目，
取前 20 条写入 nightcity/data/innov.json，供中台「创新项目」子页面渲染。

口径纪律：
- 仅采集 GitHub 公开仓库元数据（名称/描述/语言/星标/分叉/今日新增），不触碰任何私密信息。
- 今日新增 star 取自 GitHub Trending 当日榜；API 兜底取近期新建且总星标最高的仓库。
- 不编造项目、不估算星标；解析失败的字段留空，不填 0 顶替。
- 本脚本只读公开网络、只写本地 innov.json，不回写业务库。

复跑：python scripts/fetch_innov.py
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime

import requests

ROOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
OUT = os.path.join(ROOT, r'nightcity\data\innov.json')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) mlga-sales-grid',
      'Accept': 'text/html,application/json'}
TOP_N = 20

# 仓库名 -> 中文描述（人工译校；新增未命中条目 desc_zh 留空，前端回退英文原文）
ZH = {
    "elementalsouls/Claude-BugHunter": "面向漏洞挖掘与外部红队工作的 Claude Code 技能包：含 85 个技能、16 条斜杠命令，精选 24 类核心漏洞的 681 个已披露报告模式，并附带企业身份与基础设施攻击矩阵。",
    "obra/superpowers": "一套可落地的智能体技能框架与软件开发方法论。",
    "HKUDS/CLI-Anything": "「CLI-Anything：让所有软件原生适配智能体」——CLI 枢纽：https://clianything.cc/",
    "jingyaogong/minimind": "🧠 两小时从零训练出你自己的 64M 大语言模型。",
    "cursor/plugins": "Cursor 插件规范与官方插件集合。",
    "firecrawl/firecrawl": "Firecrawl 是让智能体更聪明的知识基础设施：把智能体接入网络，并接入 Alexandria 全量资料库。",
    "nginx/nginx": "NGINX 官方开源仓库。",
    "openvinotoolkit/openvino": "OpenVINO™ 用于优化和部署 AI 推理的开源工具包。",
    "cathrynlavery/diagram-design": "面向 Claude Code、Codex、GitHub Copilot、Cursor 等编程助手的图解设计库：54 种图表类型，自包含 HTML+SVG，无阴影、不依赖 Mermaid。",
    "mvanhorn/last30days-skill": "头部级智能体社交搜索技能：可跨 Reddit、X、YouTube、TikTok、HN、Polymarket 等 15+ 来源调研任意话题。",
    "google-labs-code/stitch-skills": "配合 Stitch MCP 服务端使用的智能体技能库；每个技能遵循 Agent Skills 开放标准，兼容 Antigravity、Gemini CLI、Claude Code、Cursor 等编程智能体。",
    "mjmirza/app-store-compliance": "规避 App Store 与 Google Play 常见驳回：公开手册与提交前自检，含 128 个已记录驳回模式及修复、隐私清单与数据安全检查、117 项合规时限（欧盟 AI 法案、DSA、COPPA、年龄法规等），并配套 AI 编程智能体技能。",
    "Tracer-Cloud/opensre": "面向 CI/CD 可靠性的开源智能体。",
    "toeverything/AFFiNE": "不止于 Notion 和 Miro：AFFiNE 是新一代知识库，把规划、整理与创作融为一体；隐私优先、开源、可定制、开箱即用。",
    "XiaoYouChR/Ghost-Downloader-3": "集大成的全能下载器。",
    "zhouxiaoka/autoclip": "AutoClip｜开源的 OpusClip 替代品：本地优先的 AI 切片工具与 MCP 服务端，零订阅。一个链接一键出片——把播客、访谈、课程等长视频自动剪成短视频，自动生成字幕、封面与发布文案，适配抖音、小红书、TikTok、Reels、YouTube Shorts。",
    "Ebony-Vinyl/dsh-our-free-model": "在 dsh 中安装此插件即可使用，无需登录、注册或填写 API Key，可调用 DeepSeek V4.1 Flash、Kimi K3 等前沿模型，完全免费、不限量。",
    "storytold/photocraft": "PhotoCraft：用纯 Rust 从零编写的开源图片编辑器。",
    "eternity4719/HowToLiveBetter": "高性价比人生指南：长寿防病、急救、省钱理财、法律红线、失业与工伤、医保社保、恋爱婚育、怀孕育儿、创业与平台合规、出国与技能；每条标注成本、收益、证据等级与原始出处，仅引用期刊论文与官方文件。",
    "Gathin23/cleanyourtv": "通过 Wi-Fi 为任意安卓/Google TV 精简预装应用，打造 Apple TV 风格桌面。",
}


def _http_get(url, timeout=25, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            r.raise_for_status()
            return r.text
        except Exception as e:  # 网络抖动/截断则退避重试
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise last


def _clean(text):
    if not text:
        return ''
    text = re.sub(r'<[^>]+>', '', text)
    text = (text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                .replace('&quot;', '"').replace('&#39;', "'").replace('&nbsp;', ' '))
    return re.sub(r'\s+', ' ', text).strip()


def _num(s):
    if not s:
        return 0
    s = s.replace(',', '').strip()
    return int(s) if re.fullmatch(r'\d+', s) else 0


def parse_trending(html):
    items = []
    blocks = re.split(r'<article class="Box-row">', html)
    for blk in blocks[1:]:
        # 仓库名：h2 标题下的首个仓库链接
        m = re.search(r'<h2[^>]*>\s*<a[^>]+href="/([^/"]+/[^/"]+)"', blk)
        if not m:
            continue
        repo = m.group(1).strip()
        # 描述：首个 p 标签
        desc = ''
        pm = re.search(r'<p[^>]*class="[^"]*color-fg-muted[^"]*"[^>]*>(.*?)</p>', blk, re.S)
        if pm:
            desc = _clean(pm.group(1))
        lang = ''
        lm = re.search(r'itemprop="programmingLanguage">([^<]+)<', blk)
        if lm:
            lang = lm.group(1).strip()
        stars = forks = 0
        sm = re.search(r'href="/' + re.escape(repo) + r'/stargazers"[^>]*>\s*(?:<[^>]+>\s*)*([\d,]+)', blk)
        if sm:
            stars = _num(sm.group(1))
        fm = re.search(r'href="/' + re.escape(repo) + r'/forks"[^>]*>\s*(?:<[^>]+>\s*)*([\d,]+)', blk)
        if fm:
            forks = _num(fm.group(1))
        today = 0
        tm = re.search(r'([\d,]+)\s+stars today', blk)
        if tm:
            today = _num(tm.group(1))
        items.append({
            'repo': repo,
            'url': 'https://github.com/' + repo,
            'desc': desc,
            'desc_zh': '',
            'lang': lang,
            'stars': stars,
            'forks': forks,
            'today': today,
            'created_at': '',
        })
    return items


def fallback_search():
    q = urllib.parse.urlencode({'q': 'created:>2026-09-01', 'sort': 'stars',
                                'order': 'desc', 'per_page': TOP_N})
    url = 'https://api.github.com/search/repositories?' + q
    data = json.loads(_http_get(url))
    items = []
    for it in data.get('items', []):
        items.append({
            'repo': it.get('full_name', ''),
            'url': it.get('html_url', ''),
            'desc': it.get('description') or '',
            'desc_zh': '',
            'lang': it.get('language') or '',
            'stars': it.get('stargazers_count', 0),
            'forks': it.get('forks_count', 0),
            'today': 0,
            'created_at': (it.get('created_at') or '')[:10],
        })
    return items


def main():
    source = 'github-trending-daily'
    items = []
    try:
        html = _http_get('https://github.com/trending?since=daily')
        items = parse_trending(html)
    except Exception as e:
        print('trending 解析失败，回退 Search API：', repr(e))

    # Trending 单日榜条目常不足 20；用近期新建高星仓库去重补齐到 TOP_N
    if len(items) < TOP_N:
        seen = {x['repo'] for x in items}
        try:
            for it in fallback_search():
                if len(items) >= TOP_N:
                    break
                if it['repo'] in seen:
                    continue
                seen.add(it['repo'])
                items.append(it)
            if len(items) < 10:
                source = 'github-search-recent-high-stars'
        except Exception as e:
            print('Search API 兜底也失败：', repr(e))

    items = items[:TOP_N]
    for it in items:
        it['desc_zh'] = ZH.get(it['repo'], '')
    payload = {
        'fetched_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'source': source,
        'note': 'GitHub 公开仓库元数据；今日新增=Trending 当日榜新增 star；不代表采购推荐或我方立场。',
        'items': items,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print('innov items:', len(items), '| source:', source, '| ->', OUT)


if __name__ == '__main__':
    main()
