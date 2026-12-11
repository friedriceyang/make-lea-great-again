# -*- coding: utf-8 -*-
"""品牌/品线到期查询（数据来自「JD链路品线表」，构建脚本见 assets/品牌品线到期.json）

用法：
    from expiry import lookup
    info = lookup(shop_name="示例店铺", brand="示例品牌", category="一级类目---二级类目---三级类目")
    # -> {"expire": "2026-12-31", "days": 36, "warn": "临期", "line": "运动户外-健身训练-跳绳",
    #     "level": "一般产品线", "grade": "一级授权", "note": ""}
"""
import json, os, re
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_ROOT = os.path.dirname(HERE)
ASSET = os.path.join(PKG_ROOT, "assets", "品牌品线到期.json")


def _shop_config():
    """轻量读取配置里的店铺段（不触发账号校验），供店铺映射/机构词使用。"""
    for name in ("config.json", "config.example.json"):
        p = os.path.join(PKG_ROOT, name)
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    return json.load(f).get("shops") or {}
            except Exception:
                pass
    return {}


_SC = _shop_config()
# 报备/商品库里出现的店铺名 → 品线表里的店铺简称；团队映射在 config.json 的 shops.map 配置
SHOP_MAP = _SC.get("map") or {}
# 机构/品牌前缀词 → 简称；团队映射在 config.json 的 shops.org_word 配置
ORG_WORD = _SC.get("org_word") or {}
CAT_WORD = {"居家": "居家", "户外": "户外", "3C": "3C", "工业品": "工业品", "消费品": "消费品", "健康": "健康", "汽车": "汽车"}

_cache = {"data": None}


def _asset():
    if _cache["data"] is None:
        try:
            with open(ASSET, encoding="utf-8") as f:
                _cache["data"] = json.load(f)
        except Exception:
            _cache["data"] = {"exact": {}, "shop_brand": {}}
    return _cache["data"]


def normalize_shop(name):
    """按 config 里的 shops.map / shops.org_word 把店铺全称归一到品线表简称；无映射时返回空串"""
    s = str(name or "").strip()
    if not s:
        return ""
    if s in SHOP_MAP:
        return SHOP_MAP[s]
    org = next((v for k, v in ORG_WORD.items() if k.upper() in s.upper()), "")
    cat = next((v for k, v in CAT_WORD.items() if k.upper() in s.upper()), "")
    if org and cat:
        cand = f"{org}-{cat}"
        # 共建店铺单独判断
        if "共建" in s:
            cand += "共建"
        return cand
    return ""


def _days(exp):
    try:
        d = datetime.strptime(exp, "%Y-%m-%d").date()
        return (d - date.today()).days
    except Exception:
        return None


def lookup(shop_name=None, brand=None, category=None):
    """返回 {expire, days, warn, line, level, grade, note}；查不到返回 {}（展示为 —）"""
    a = _asset()
    exact, sb = a.get("exact") or {}, a.get("shop_brand") or {}
    brand = str(brand or "").strip()
    if not brand:
        return {}
    shop = normalize_shop(shop_name)
    cats = [x.strip() for x in re.split(r"---+", str(category or "")) if x.strip()]
    hit, note = None, ""
    if shop and cats:
        k = "|".join([shop, brand] + (cats + ["", "", ""])[:3])
        hit = exact.get(k)
    if hit is None and shop:
        rows = sb.get(f"{shop}|{brand}")
        if rows:
            rows = sorted(rows, key=lambda x: x[1])
            exp = rows[0][1]
            hit = {"e": exp, "l": "", "g": ""}
            if len({r[1] for r in rows}) == 1:
                note = ""
            else:
                note = f"该店铺该品牌共{len(rows)}条品线、{len({r[1] for r in rows})}个到期日，此处取最早"
            # 若恰好类目前两段能对上，用它更准确的品线
            for line, e in rows:
                if cats and line.startswith("-".join(cats[:2])):
                    hit = {"e": e, "l": line, "g": ""}
                    break
    if hit is None:
        # 跨店铺兜底：同品牌在其他店铺有授权
        cand = [(k.split("|", 1)[1], v) for k, v in sb.items() if k.endswith("|" + brand)]
        if cand:
            shops, exps = [], set()
            for sh, rows in cand:
                shops.append(sh)
                exps.update(r[1] for r in rows)
            exp = sorted(exps)[0]
            hit = {"e": exp, "l": "", "g": ""}
            note = f"本店铺无授权记录；同品牌在{'、'.join(sorted(set(shops))[:3])}有授权"
    if not hit:
        return {}
    exp = hit.get("e")
    d = _days(exp)
    if exp.startswith("9999"):
        warn = "长期"
    elif d is None:
        warn = ""
    elif d < 0:
        warn = "已过期"
    elif d <= 60:
        warn = "临期"
    else:
        warn = ""
    line = hit.get("l") or (cats and "-".join(cats)) or ""
    return {"expire": exp, "days": d, "warn": warn, "line": line,
            "level": hit.get("l") or "", "grade": hit.get("g") or "", "note": note}


def line_text(info, max_len=None):
    """用于表格/TXT 的「品线」显示文本"""
    if not info:
        return "—"
    t = info.get("line") or "—"
    if max_len and len(t) > max_len:
        t = t[:max_len - 1] + "…"
    return t


def expire_text(info):
    """用于表格/TXT 的「品牌到期」显示文本，如 2026-12-31(剩36天)"""
    if not info:
        return "—"
    exp = info.get("expire") or "—"
    if exp.startswith("9999"):
        return "长期"
    d = info.get("days")
    if d is None:
        return exp
    tail = "已过期" if d < 0 else f"剩{d}天"
    return f"{exp}({tail})"


if __name__ == "__main__":
    import sys
    s = sys.argv[1] if len(sys.argv) > 1 else "示例店铺"
    b = sys.argv[2] if len(sys.argv) > 2 else "示例品牌"
    c = sys.argv[3] if len(sys.argv) > 3 else "一级类目---二级类目---三级类目"
    print(json.dumps(lookup(s, b, c), ensure_ascii=False))
