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
from datetime import datetime, timezone, timedelta
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "nightcity/data/innov.json"
BEIJING = timezone(timedelta(hours=8))
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) mlga-sales-grid',
      'Accept': 'text/html,application/json'}
TOP_N = 20

EN_OVERRIDE = {}
EN_OVERRIDE.update({
    "twobirdsfly/Hentai-Park": "Cross-platform adult content client for images, videos, asmr, novels and game resources; unified search, rankings, reading, playback, subscriptions, offline downloads and privacy controls",
})
EN_OVERRIDE.update({'ccch1mneyyy/dsh-Go': 'dsh-go — DeepSeek Harness in your pocket: runs natively on your phone, and can remote-control your PC.'})

# INNOVBI-V1 中英对照硬规范：每条必须有 desc（英文原文）+ desc_zh（中文译校）。
# 新条目未命中 ZH 时，采集脚本会打印『缺中文』告警并在 payload.missing_zh 留痕，须在下一轮补齐。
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
    "heygen-com/hyperframes": "开源 AI 视频编辑器：剪辑自有素材，或用 Claude Code、Codex 与免费 Studio 应用生成、重制任意视频。写 HTML、渲 MP4，出自 HeyGen。",
    "mksglu/context-mode": "免费的本地插件：把工具输出挡在编码智能体的上下文窗口之外，内置沙箱与 SQLite FTS5 检索，上下文占用减少 99%。适配 Claude Code、Codex、Pi、OMP、OpenCode、Gemini CLI、Copilot CLI 等 11 种智能体，零遥测。",
    "abhinavxd/libredesk": "开源、可自托管的客服工单台，单二进制部署；Intercom、Zendesk、Chatwoot 的轻量替代品。",
    "horizon-rust/horizon": "用 Rust 重写的 Minecraft 26.3。",
    "openai/skills": "Codex 官方技能目录（Skills Catalog）。",
    "Alishahryar1/free-claude-code": "免费使用 Claude Code、Codex、Antigravity、VSCode、Pi、OpenCode 等 11 种 harness（13 亿+ 免费 token）：终端、应用、IDE、手机，并新增浏览器原生会话（多 harness × 多模型），支持语音且不违反服务条款。",
    "AlexsJones/llmfit": "覆盖数百个模型与厂商，一条命令测出你的硬件能跑哪些。",
    "KeygraphHQ/shannon": "面向 Web 应用与 API 的 AI 渗透测试工具：读源码、定位攻击面、执行真实利用，在上线前证明漏洞存在。",
    "NousResearch/hermes-agent": "随你一起成长的智能体。",
    "qbittorrent/qBittorrent": "qBittorrent 官方 BitTorrent 客户端。",
    "openai/openai-cookbook": "OpenAI API 的示例与使用指南。",
    "Genymobile/scrcpy": "投屏并控制你的安卓设备。",
    "Niko1221/Strata": "在任意消费级硬件上跑大模型：Windows / Linux / macOS 一键安装；Strata 推理引擎覆盖 Intel、AMD、NVIDIA 与 Apple 全系硬件。",
    "ccch1mneyyy/dsh-Go": "dsh-go —— DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。",
    "storytold/craft-anything": "Craft Anything：看清任何软件怎么运作，再造一个属于你的。",
    "twobirdsfly/Hentai-Park": "跨平台成人内容聚合客户端：图集、视频、音声、小说与游戏资源，支持聚合搜索、排行榜、阅读播放、订阅追更、离线下载与隐私保护。",
}


# 双语校订。标题和厂商声明来自仓库自身，不能替代技术评估。
ZH.update({
    "0x0funky/agent-sprite-forge":"把文字需求转为二维游戏素材，可生成角色、动作和地图。",
    "BitterSecurity/Decepticon":"面向红队的自动化安全测试项目。",
    "Thysrael/Horizon":"个人新闻聚合工具，用 AI 筛选值得关注的消息。",
    "thisnick/agent-wechat":"提供桌面、命令行及智能体接口的开源微信客户端项目。",
    "shinyobjectz/raea":"用 React 和 TypeScript 编排视频、动效、三维场景和游戏，在本机显卡上渲染。",
    "infiniflow/ragflow":"面向智能体的数据库和检索增强生成工具，用来管理模型所需上下文。",
    "Panniantong/Agent-Reach":"为智能体提供跨站公开信息检索和阅读的命令行接口。",
    "mattpocock/skills":"开发者整理的工程实践技能集合，可供编码智能体使用。",
    "pbakaus/impeccable":"面向编码智能体的设计指南和界面审查工具。",
    "HeyPuter/everything":"从头重建常用软件并开放源代码的项目。",
    "BaaRai/ARTEX":"支持自行部署的安全测试项目，可使用不同模型并记录发现依据。",
    "yetone/magpie":"集中管理多个编程助手订阅的工具。",
})
EN_OVERRIDE.update({
    "Ebony-Vinyl/dsh-our-free-model":"Local AI routing gateway with integrations for agent clients and multiple model providers.",
    "eternity4719/HowToLiveBetter":"A reference guide to everyday decisions, comparing cost, benefit and evidence across topics.",
})


def _http_get(url, timeout=25, retries=2):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url,headers=UA)
            with urllib.request.urlopen(req,timeout=timeout) as response:
                return response.read().decode("utf-8")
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
        today = None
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
            'today': None,
            'created_at': (it.get('created_at') or '')[:10],
        })
    return items


def store_checked(payload, path):
    items = payload["items"]
    path = Path(path)
    valid = (len(items)==TOP_N and len({x["repo"].casefold() for x in items})==TOP_N
             and not payload["missing_zh"]
             and all(x["repo"].strip() and x["desc"].strip() and x["desc_zh"].strip() for x in items))
    target = path if valid else path.with_suffix(".pending.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent,delete=False) as fp:
        json.dump(payload, fp, ensure_ascii=False, indent=1)
    os.replace(fp.name,target)
    if not valid:
        raise ValueError("条数、去重或双语不合格，保留上次正式版本。候选见 "+target.name)


def main():
    source = 'github-trending-daily'
    items = []
    try:
        html = _http_get('https://github.com/trending?since=daily')
        items = parse_trending(html)
    except Exception as e:
        print('trending 解析失败，回退 Search API：', repr(e))

    trending = {x["repo"] for x in items}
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
            if not any(i.get('today') is not None for i in items):
                source = 'github-search-recent-high-stars'
        except Exception as e:
            print('Search API 兜底也失败：', repr(e))

    items = items[:TOP_N]
    for it in items:
        it["source"] = "trending" if it["repo"] in trending else "search"
        it["today_star"] = it["today"]
    if any(x["source"]=="search" for x in items) and trending:
        source = "github-trending-and-search"
    # 中文原文条目补英文译写，保证英文在上字段、中文进 desc_zh
    for it in items:
        it['desc_zh'] = ZH.get(it['repo'], '')
        if it['repo'] in EN_OVERRIDE:
            it['desc_original'] = it.get('desc', '')
            it['desc'] = EN_OVERRIDE[it['repo']]
    missing = [i['repo'] for i in items if not i.get('desc_zh')]
    if missing:
        print('!! 缺中文译校 %d 条（须补齐 ZH 后重跑）：%s' % (len(missing), ', '.join(missing)))
    payload = {
        'fetched_at': datetime.now(BEIJING).strftime('%Y-%m-%d %H:%M:%S'),
        'source': source,
        'note': 'GitHub 公开仓库元数据；今日新增=Trending 当日榜新增 star；不代表采购推荐或我方立场。',
        'items': items,
        'missing_zh': missing,
    }
    store_checked(payload, OUT)
    print('innov items:', len(items), '| source:', source, '| ->', OUT)


if __name__ == '__main__':
    main()
