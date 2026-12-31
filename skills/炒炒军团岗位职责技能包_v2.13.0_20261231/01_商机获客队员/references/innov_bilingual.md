# 创新项目中英对照 · 执行细则

## 一、字段样例

```json
{
  "repo": "heygen-com/hyperframes",
  "url": "https://github.com/heygen-com/hyperframes",
  "lang": "TypeScript",
  "stars": 104438,
  "forks": 9840,
  "today_star": 1514,
  "desc": "Open-source AI video editor: edit your own footage, or create and remake any video with Claude Code, Codex or the free Studio app. Write HTML, render MP4. By HeyGen.",
  "desc_zh": "开源 AI 视频编辑器：剪辑自有素材，或用 Claude Code、Codex 与免费 Studio 应用生成、重制任意视频。写 HTML、渲 MP4，出自 HeyGen。"
}
```

中文原文仓库：

```json
{
  "repo": "ccch1mneyyy/dsh-Go",
  "desc": "dsh-go — DeepSeek Harness in your pocket: runs natively on your phone, and can remote-control your PC.",
  "desc_zh": "dsh-go —— DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。",
  "desc_original": "dsh-go — DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。"
}
```

## 二、译校口径

- 结构：**产品定位 + 核心能力 + 关键差异（免费/本地/开源/跨平台等）**，一句话到两句话，控制在 60–110 字。
- 保留英文：产品名、框架名、模型名、协议名（Claude Code / Codex / SQLite FTS5 / Rust / MP4）不译。
- 不添加原文没有的结论（不写"强烈推荐""最好用"）；不省略原文的限定条件（如 "free"、"local"、"zero telemetry"）。
- 数字口径照抄原文（Star、token 量、条数），不四舍五入到失真。

## 三、自检命令

```powershell
$env:PYTHONUTF8=1
python -c "import json,io;d=json.load(io.open(r'<中台根>\nightcity\data\innov.json',encoding='utf-8'));print('缺中文:',[i['repo'] for i in d['items'] if not i.get('desc_zh')])"
```

输出 `缺中文: []` 才算过。

## 四、页面呈现规则（前端已实现，不需改模板）

- 中文（`desc_zh`）在上，主色、两行截断。
- 英文（`desc`）在下，灰色小字、两行截断。
- 两条都缺才显示 `—`；只有中文或只有英文，属于数据缺陷，不是前端问题。
