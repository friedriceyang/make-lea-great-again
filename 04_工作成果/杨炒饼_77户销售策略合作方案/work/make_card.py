# -*- coding: utf-8 -*-
"""客户合作方案卡页生成器（固定版式，77户全量覆盖）。
用法: python make_card.py <页序1-17> "<页标题>" <输出文件>
"""
import json, os, sys
from xml.sax.saxutils import escape

W = r"D:\makeleagreatagain\04_工作成果\杨炒饼_77户销售策略合作方案\work"
pages = json.load(open(os.path.join(W, "card_pages.json"), encoding="utf-8"))

INK = "rgba(28,36,32,1)"
MAIN = "rgba(30,77,58,1)"
MUTED = "rgba(99,106,113,1)"
GREY_L = "rgba(218,222,227,1)"
LIGHT2 = "rgba(233,243,238,1)"
FONT = "微软雅黑"

STRAT = {"A": "存量深耕", "B": "增长突破", "C": "复购维护", "D": "潜力培育"}
CUT = {"A": "切入：已复购品类→核对补货节奏", "B": "切入：高频订单关联配套品类",
       "C": "切入：上次采购的补货节点", "D": "切入：首单品类的使用体验"}
VER = {"A": "验证：下周期采购计划与预算", "B": "验证：使用场景与未满足需求",
       "C": "验证：近期使用情况与补货", "D": "验证：客户背景与采购可能"}
ACT = {"A": "动作：汇总结构→预约回顾", "B": "动作：画像→候选→验证",
       "C": "动作：按复购周期触达", "D": "动作：建档→观察二采"}
ACT_G = {"A": "动作：核实红冲→预约回顾", "B": "动作：核实红冲→画像→验证",
         "C": "动作：核实红冲→再触达", "D": "动作：核实红冲→建档"}
WIN = {"A": "2周复核·1月首触", "B": "2周画像·1月验证",
       "C": "按复购周期", "D": "季度内观察"}


def tb(x, y, w, h, text, size=14, color=INK, bold=False, align="left", wrap=True, spacing=None, ls=None):
    attrs = f'textType="body" fontSize="{size}" color="{color}" textAlign="{align}"'
    if bold:
        attrs += ' bold="true"'
    if not wrap:
        attrs += ' wrap="false"'
    if spacing:
        attrs += f' lineSpacing="{spacing}"'
    if ls is not None:
        attrs += f' letterSpacing="{ls}"'
    return (f'  <shape type="text" topLeftX="{x}" topLeftY="{y}" width="{w}" height="{h}">\n'
            f'    <content {attrs}><p>{escape(text)}</p></content>\n  </shape>\n')


def build(pidx, title):
    p = pages[pidx - 1]
    L = p["层"]
    cs = p["客户"]
    n_layer = sum(1 for q in pages if q["层"] == L)
    total_pages = 29
    out = []
    out.append('<slide xmlns="https://www.larkoffice.com/sml/2.0">\n<data>\n')
    # 页眉章节标签
    tag = f"客户合作方案 ｜ {L}层 · {STRAT[L]} ｜ 第{p['层内页序']}/{n_layer}页 · 本页{len(cs)}户"
    out.append(tb(56, 28, 700, 20, tag, 14, MUTED, ls=0.5))
    out.append(tb(56, 50, 848, 38, title, 26, INK, bold=True, wrap=False, ls=0.2))
    out.append(f'  <line startX="56" startY="96" endX="904" endY="96">\n    <border color="{GREY_L}" width="1"/>\n  </line>\n')

    y0 = 104
    for i, c in enumerate(cs):
        y = y0 + i * 76
        nm = c["名称"]
        out.append('  <!-- citation: [%d] -->\n' % c["ref_id"])
        out.append(tb(56, y + 2, 460, 24, nm, 15, INK, bold=True, wrap=False))
        out.append(tb(520, y + 4, 124, 20, c["编码"], 14, MUTED, wrap=False))
        out.append(tb(644, y + 4, 78, 20, f'{c["分层"]}·{c["优先级"]}', 14, MAIN, bold=True, wrap=False))
        out.append(tb(726, y + 4, 178, 20, f'{c["业绩"]}万·{c["笔数"]}笔·{c["活跃月"]}月', 14, INK, wrap=False))
        # 第二行
        feat = c["特征短语"]
        cat = f'{c["渠道短语"]}｜{feat}'
        out.append(tb(56, y + 27, 310, 20, cat, 14, INK, wrap=False))
        out.append(tb(376, y + 27, 84, 20, STRAT[L], 14, MAIN, bold=True, wrap=False))
        out.append(tb(464, y + 27, 440, 20, CUT[L], 14, INK, wrap=False))
        # 第三行
        out.append(tb(56, y + 51, 290, 20, VER[L], 14, INK, wrap=False))
        gated = c["门禁"] == "先内部复核"
        if c["门禁项"] and "零业绩" in c["门禁项"]:
            act = "动作：核实零业绩原因"
        else:
            act = ACT_G[L] if gated else ACT[L]
        out.append(tb(356, y + 51, 246, 20, act, 14, INK, wrap=False))
        out.append(tb(608, y + 51, 172, 20, WIN[L], 14, INK, wrap=False))
        out.append(tb(788, y + 51, 116, 20, "先内部复核" if gated else "可对外接触", 14,
                      MAIN if gated else MUTED, bold=gated, wrap=False))
        if i < len(cs) - 1:
            yy = y + 72
            out.append(f'  <line startX="56" startY="{yy}" endX="904" endY="{yy}">\n    <border color="{GREY_L}" width="1"/>\n  </line>\n')

    out.append(tb(56, 494, 700, 18,
                  "来源：V3.1 客户画像库 / 精准销售策略库 / 客户经营作战清单（77户全量）｜业绩单位：万元｜全部为内部准备态，不对外承诺价格、折扣、交期与供货",
                  12, MUTED, wrap=False))
    out.append(tb(824, 494, 80, 18, f"{pidx + 8:02d} / 29", 12, MUTED, align="right", wrap=False))
    out.append('</data>\n<note>\n<content textType="body" fontSize="14">\n')

    tot = sum(float(c["业绩"]) for c in cs)
    gate_c = [c for c in cs if c["门禁"] == "先内部复核"]
    note = [
        f"本页共{len(cs)}户{L}层客户，本组合计业绩{tot:.2f}万元。",
        f"这一层统一走「{STRAT[L]}」：{CUT[L][3:]}，需要确认的是{VER[L][3:]}。",
    ]
    if gate_c:
        note.append("其中" + "、".join(c["名称"] for c in gate_c) + "存在红冲或数据异常，原因未明前只做内部复核，不得对外联系或报价。")
    else:
        note.append("本页客户无红冲与零业绩记录，可进入对外接触，但每次接触前先核对授权与库存，不承诺价格与交期。")
    note.append("时间安排按" + WIN[L] + "执行，T+14 未拿到立项与时间窗的，转季度维护，不重复推送。")
    note.append("客户编码与源表逐字一致，业绩、笔数、活跃月全部取自客户画像库，可在原表核对。")
    for s in note:
        out.append("<p>%s</p>\n" % escape(s))
    out.append('</content>\n</note>\n</slide>\n')
    return "".join(out)


if __name__ == "__main__":
    pidx = int(sys.argv[1])
    title = sys.argv[2]
    outfile = sys.argv[3]
    xml = build(pidx, title)
    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    open(outfile, "w", encoding="utf-8", newline="\n").write(xml)
    print("written", outfile, len(xml))
