# -*- coding: utf-8 -*-
# 分段 TTS：edge-tts 中文男声 -> audio/segXX.mp3；写 tts_manifest.json（帧图 + 时长）
import asyncio, json, os, subprocess, edge_tts

BASE = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\reports\video_build'
AUD = os.path.join(BASE, 'audio')
FFPROBE = r'C:\Users\LEA\DoubaoWork\tools\ffmpeg\bin\ffprobe.exe'
os.makedirs(AUD, exist_ok=True)

VOICE = 'zh-CN-YunyangNeural'  # 沉稳男声（新闻播报）
RATE = '+18%'

SEGS = [
  dict(id='S1', frames=['frame_s1.png'],
       text='军政企电商采购的商机，散落在公告、政策和客户历史里，靠人一条条盯，慢、易漏、难追溯。在这片销售旷野上，有一支七岗协同的 AI 作战团队，炒炒军团。'),
  dict(id='S2', frames=['p1_ov.png'],
       text='线索成百上千条，口径不一、状态不一，有的待核验，有的已过期。要找全、分清、对上号，靠的不是某个人更努力，而是一套分工明确、数据留痕的体系。'),
  dict(id='S3', frames=['arch.png'],
       text='体系一指挥岗统筹、六专业岗分工。00 杨炒饭，指挥官：拆卡派活、审核汇总。01 杨炒面，获客：检索标讯、核源去重分级。02 杨炒粉，研客户：背景历史与需求定级。03 杨炒饼，定策略：切入点、话术与节奏。04 杨炒蛋，接交付：SKU、库存、授权核查。05 杨炒锅，管台账：复算勾稽、回填归档。06 杨炒勺，做复盘：预测分层、沉淀经验。'),
  dict(id='S4', frames=['arch.png'],
       text='打个比方，这像一支编制完整的小队：有人侦察，有人研敌，有人定打法，有人交付，有人记账，有人复盘。夜之城中台，就是脚下这张作战地图。'),
  dict(id='S5', frames=['flow.png'],
       text='任务这样闭环：一句话进来，拆成责任岗、输入、动作、产出、验收标准的任务卡；无依赖并行，有依赖串行。每张卡过五关：可追溯、不编造、三态分开、合规、授权；报价、合同、改库存、外发，未授权只出建议稿。回填、重建、校验、实读一致，才交付留痕。'),
  dict(id='S6', frames=['p1_ov.png','p2_perf.png','p3_main.png'],
       text='中台九页，先看经营盘面。总览页有成交、订单、客户、集中度指标，月度柱线、资讯六类流、渠道与产品线金额、标讯省份、客户分层，内嵌晶体舞台与地域地图。业绩页看后台实取累计、峰值与月均订单；主营页看品类结构与九类体系。'),
  dict(id='S7', frames=['p4_opp.png'],
       text='商机页是获客主阵地。公开标讯、已匹配、线索三层过滤汇成商机漏斗；匹配等级 M1、M2、M3；品类环图看清需求分布；预算前十省份标出集中区域；匹配池预算前十二，列项目、省份、预算与剩余天数。分组卡片一户一卡，写明采购方、品类、等级与理由；下方是理由明细和线索清单。线索不计商机，过期标注，未核实待核验。'),
  dict(id='S8', frames=['p5_goods.png','p6_cust.png','p6b_cust_modal.png'],
       text='商品情报页，八维字段是为后续主数据预留的空态框架。客户页，分层分布与可检索清单并列；点开一户，就是画像、业绩、偏好、复购、风险、策略、复盘七段档案。'),
  dict(id='S9', frames=['p7_risk.png','p8_agent.png','p9_innov.png'],
       text='风险决策页：风险高中低分布，审批与告警并列，外部动作一律授权。团队监控页：七岗、完成、阻断、留痕四类指标与审计日志；不做实时心跳，只记台账。情报页：GitHub 趋势中文化，X 热帖待接入。'),
  dict(id='S10', frames=['frame_s8.png'],
       text='找商机，追全国盘公开线索；研客户，把背景、历史与风险摊在图上；定打法、接交付，步步有留痕；管台账、做复盘，让经验沉淀、团队进化。这就是炒炒军团，让每条商机、每个客户，都有迹可循。'),
]

def dur(path):
    r = subprocess.run([FFPROBE,'-v','error','-show_entries','format=duration','-of','csv=p=0',path],
                        capture_output=True, text=True)
    return round(float(r.stdout.strip()), 3)

async def main():
    manifest = []
    for seg in SEGS:
        out = os.path.join(AUD, seg['id'] + '.mp3')
        c = edge_tts.Communicate(seg['text'], VOICE, rate=RATE)
        await c.save(out)
        d = dur(out)
        manifest.append(dict(id=seg['id'], text=seg['text'], frames=seg['frames'], duration=d))
        print(f"{seg['id']}  {d:.2f}s  frames={','.join(seg['frames'])}")
    with open(os.path.join(BASE, 'tts_manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"TOTAL {sum(m['duration'] for m in manifest):.2f}s")

asyncio.run(main())
