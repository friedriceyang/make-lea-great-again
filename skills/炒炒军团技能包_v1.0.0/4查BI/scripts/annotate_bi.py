# -*- coding: utf-8 -*-
"""给 BI 看板截图加黄色框选（黄框标注），用于汇报 / 发群。

用法:
  python annotate_bi.py <截图路径> --preset sa00:业务员姓名     # 框销售事业部看板里某业务员整行
  python annotate_bi.py <截图路径> --preset spl05:部门名        # 框业务员看板里某个二三级组织块
  python annotate_bi.py <截图路径> --box 20,746,1912,878 --label "部门名"   # 手动给坐标
可一次框多个: --preset sa00:张三 --preset sa00:李四

输出: 同目录 <原名>_标注.png，并打印路径。
坐标存在 ../config/annotate_presets.json；表结构变了要重新量一次。
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRESET_FILE = os.path.join(ROOT, "config", "annotate_presets.json")
YELLOW = (255, 215, 0)


def load_presets():
    with open(PRESET_FILE, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    return (s or "").replace(" ", "").replace("部", "部").strip()


def resolve(preset, board, name):
    p = preset[board]
    name = norm(name)
    if board == "sa00":
        rows = [norm(r) for r in p["rows"]]
        if name not in rows:
            sys.exit("sa00 行里没有「%s」，可选：%s" % (name, "、".join(p["rows"])))
        i = rows.index(name)
        y1 = p["row_y0"] + p["row_h"] * i
        y2 = y1 + p["row_h"] - 2
        x1, x2 = p["table_x"]
        return (x1, y1, x2, y2)
    blocks = {norm(k): v for k, v in p["blocks"].items()}
    if name not in blocks:
        sys.exit("spl05 分组里没有「%s」，可选：%s" % (name, "、".join(p["blocks"])))
    y1, y2 = blocks[name]
    x1, x2 = p["table_x"]
    return (x1, y1, x2, y2)


def draw_boxes(image_path, presets, specs, out=None, label="", width=5):
    """给图片画黄框。specs 形如 ["sa00:业务员姓名", "spl05:部门名"]，返回输出路径。"""
    from PIL import Image, ImageDraw, ImageFont
    boxes = []
    for spec in specs:
        board, name = spec.split(":", 1)
        board = board.strip().lower()
        if board not in presets:
            sys.exit("未知看板「%s」" % board)
        boxes.append(resolve(presets, board, name.strip()))
    im = Image.open(image_path).convert("RGB")
    d = ImageDraw.Draw(im)
    for (x1, y1, x2, y2) in boxes:
        d.rectangle((x1, y1, x2, y2), outline=YELLOW, width=width)
        if label:
            try:
                font = ImageFont.truetype("msyh.ttc", 22)
            except Exception:
                font = ImageFont.load_default()
            d.text((max(0, x1 - 90), y1 + 4), label, fill=YELLOW, font=font)
    base, ext = os.path.splitext(image_path)
    out = out or (base + "_标注" + (ext or ".png"))
    im.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--preset", action="append", default=[],
                    help="看板:目标，如 sa00:业务员姓名 / spl05:部门名，可重复")
    ap.add_argument("--box", action="append", default=[],
                    help="手动坐标 x1,y1,x2,y2，可重复")
    ap.add_argument("--label", default="")
    ap.add_argument("--out")
    ap.add_argument("--width", type=int, default=5)
    a = ap.parse_args()

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        sys.exit("需要 pillow：python -m pip install pillow")

    presets = load_presets()
    boxes = []
    for spec in a.preset:
        if ":" not in spec:
            sys.exit("--preset 格式应为 看板:目标，如 sa00:业务员姓名")
        board, name = spec.split(":", 1)
        board = board.strip().lower()
        if board not in presets:
            sys.exit("未知看板「%s」，可选：%s" % (board, "/".join(k for k in presets if not k.startswith("_"))))
        boxes.append((resolve(presets, board, name), spec))
    for b in a.box:
        nums = [int(x) for x in b.replace("，", ",").split(",")]
        if len(nums) != 4:
            sys.exit("--box 需 4 个整数：x1,y1,x2,y2")
        boxes.append((tuple(nums), "box"))
    if not boxes:
        sys.exit("至少给一个 --preset 或 --box")

    im = Image.open(a.image).convert("RGB")
    d = ImageDraw.Draw(im)
    for (x1, y1, x2, y2), tag in boxes:
        d.rectangle((x1, y1, x2, y2), outline=YELLOW, width=a.width)
        # 默认不写字（避免压住表格数据）；需要标注文字时显式 --label
        if a.label:
            try:
                font = ImageFont.truetype("msyh.ttc", 22)
            except Exception:
                font = ImageFont.load_default()
            d.text((max(0, x1 - 90), y1 + 4), a.label, fill=YELLOW, font=font)
    base, ext = os.path.splitext(a.image)
    out = a.out or (base + "_标注" + (ext or ".png"))
    im.save(out)
    print("标注完成:", out)
    for (x1, y1, x2, y2), tag in boxes:
        print("  框:", tag, (x1, y1, x2, y2))


if __name__ == "__main__":
    main()
