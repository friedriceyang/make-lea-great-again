# -*- coding: utf-8 -*-
"""平台服务费率（依据「一级类目服务费率表」）

「全渠道」= 企采（自营+慧采）、军采（慧采）、自营 都是一个价：
  3C数码 / 居家 / 消费品          8.6%
  时尚（服饰鞋靴）                 11.0%
  汽车                             10.6%
「分渠道」= 按渠道档位备注：
  户外 / 工业：慧采（军采）10.6%，自营+慧采（企采）11.6%

用法：
    from rate import rate_text
    rate_text(shop="珠海腾果居家", line="家装建材-电工电料-电料配件")
    # -> ("8.6%", "居家·全渠道（企采/军采/自营同价）")
    rate_text(shop="珠海腾果户外店", line="运动户外-户外装备-军迷装备")
    # -> ("10.6%", "户外·慧采(军采)10.6%／企采(自营+慧采)11.6%")
    rate_text(shop="珠海腾果户外店", line="运动户外-运动鞋-跑步鞋")
    # -> ("11.0%", "时尚(服饰鞋靴)·全渠道（企采/军采/自营同价）")
"""

# 店铺名关键词 → 一级类目（按顺序匹配，越具体越靠前）
SHOP_CAT = [
    ("3c", "3C数码"), ("3C", "3C数码"),
    ("居家", "居家"), ("户外", "户外"), ("工业品", "工业"), ("工业", "工业"),
    ("消费品", "消费品"), ("汽车", "汽车"), ("健康", "消费品"),
]

# 全渠道类目：不区分渠道，统一一个费率
FIXED_RATE = {"3C数码": "8.6%", "居家": "8.6%", "消费品": "8.6%", "汽车": "10.6%", "时尚": "11.0%"}
# 分渠道类目
CHANNEL_RATE = {"户外": {"hq": "10.6%", "qi": "11.6%"}, "工业": {"hq": "10.6%", "qi": "11.6%"}}
CHANNEL_TXT = {"hq": "慧采(军采)", "qi": "企采(自营+慧采)"}

# 「时尚」判定：品线里出现这些词，按服饰鞋靴 11% 计
FASHION_WORDS = ("服饰", "服装", "鞋", "靴")

DEFAULT_CHANNEL = "hq"          # 户外/工业的展示默认档：慧采(军采)10.6%，备注同时给出企采 11.6%


def shop_cat(shop=None, line=None):
    s = str(shop or "")
    for kw, cat in SHOP_CAT:
        if kw.lower() in s.lower():
            return cat
    head = str(line or "").split("-")[0]
    for cat in ("3C数码", "居家", "户外", "工业品", "消费品", "汽车", "时尚"):
        if cat and (head.startswith(cat) or cat in head):
            return "工业" if cat == "工业品" else cat
    return ""


def is_fashion(line=None):
    t = str(line or "")
    return any(w in t for w in FASHION_WORDS)


def rate_text(shop=None, line=None, channel=DEFAULT_CHANNEL):
    """返回 (费率, 备注)，如 ("8.6%", "居家·全渠道 8.6%（企采/军采/自营同价）")"""
    cat = shop_cat(shop, line)
    if is_fashion(line):
        return FIXED_RATE["时尚"], "时尚(服饰鞋靴)·全渠道，企采/军采/自营同价"
    if not cat:
        return "—", "未匹配费率表"
    if cat in FIXED_RATE:
        r = FIXED_RATE[cat]
        return r, f"{cat}·全渠道，企采/军采/自营同价"
    if cat in CHANNEL_RATE:
        ch = channel if channel in CHANNEL_RATE[cat] else DEFAULT_CHANNEL
        return (CHANNEL_RATE[cat][ch],
                f"{cat}·慧采(军采){CHANNEL_RATE[cat]['hq']}／企采(自营+慧采){CHANNEL_RATE[cat]['qi']}")
    return "—", "未匹配费率表"


if __name__ == "__main__":
    import sys
    shop = sys.argv[1] if len(sys.argv) > 1 else "珠海腾果居家"
    line = sys.argv[2] if len(sys.argv) > 2 else "家装建材-电工电料-电料配件"
    ch = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_CHANNEL
    print(rate_text(shop, line, ch))
