#!/usr/bin/env python3
"""读取京东店铺账户密码表，输出结构化店铺清单。

用法:
    python read_shops.py                      # 全量清单（默认不输出密码列）
    python read_shops.py --match 店铺简称      # 按简称/主体/账号/简码/类目模糊匹配
    python read_shops.py --with-password      # 附带密码列（仅登录核对用，勿贴进对话）
    python read_shops.py --json               # 纯 JSON 输出（默认人类可读表格）

数据源: 本地店铺账户密码表 xlsx（sheet: KA（厂直自营）账户密码）。
路径优先级: 环境变量 TANGO_SHOPS_XLSX > 包内 data/京东店铺账户密码.xlsx > --xlsx 显式指定。
账号密码以源表为准，表内更新后本脚本自动跟随，不在技能内写死凭据。
"""

import argparse
import json
import os
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("缺少 openpyxl，请先安装: pip install openpyxl", file=sys.stderr)
    sys.exit(2)

HERE = Path(__file__).resolve().parent
PKG_ROOT = HERE.parent
DEFAULT_XLSX = os.environ.get("TANGO_SHOPS_XLSX") or str(PKG_ROOT / "data" / "京东店铺账户密码.xlsx")

COLUMNS = [
    "序号", "合作主体", "主体全称", "类目", "简称", "采销",
    "商家简码", "主账号", "密码", "绑定号码", "加库存链接", "限区域链接",
]


def load_shops(xlsx_path: str, with_password: bool) -> list[dict]:
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    if not rows:
        return []

    shops: list[dict] = []
    for raw in rows[1:]:
        if raw is None or all(v is None for v in raw):
            continue
        record = dict(zip(COLUMNS, list(raw) + [None] * (len(COLUMNS) - len(raw))))
        if not record.get("主账号") and not record.get("简称"):
            continue
        if not with_password:
            record.pop("密码", None)
        # 绑定号码转字符串，避免科学计数法
        if record.get("绑定号码") is not None:
            record["绑定号码"] = str(record["绑定号码"])
        shops.append(record)
    return shops


def match_shop(shop: dict, keyword: str) -> bool:
    kw = keyword.strip().lower()
    if not kw:
        return True
    fields = ["简称", "主体全称", "合作主体", "类目", "商家简码", "主账号", "采销"]
    return any(kw in str(shop.get(f, "")).lower() for f in fields)


def main() -> None:
    ap = argparse.ArgumentParser(description="读取京东店铺账户密码表")
    ap.add_argument("--xlsx", default=DEFAULT_XLSX, help="账户密码表路径")
    ap.add_argument("--match", default="", help="按简称/主体/账号/简码/类目模糊匹配")
    ap.add_argument("--with-password", action="store_true", help="附带密码列")
    ap.add_argument("--json", action="store_true", help="纯 JSON 输出")
    args = ap.parse_args()

    path = Path(args.xlsx)
    if not path.exists():
        print(f"找不到账户密码表: {path}", file=sys.stderr)
        print("请用 --xlsx 指定表路径，或设置环境变量 TANGO_SHOPS_XLSX 指向该 xlsx。", file=sys.stderr)
        sys.exit(1)

    shops = [s for s in load_shops(str(path), args.with_password) if match_shop(s, args.match)]

    if args.json:
        print(json.dumps(shops, ensure_ascii=False, indent=2))
        return

    if not shops:
        print("未匹配到店铺。")
        return

    for s in shops:
        print(f"[{s.get('序号')}] {s.get('简称')}  类目={s.get('类目')}  主体={s.get('主体全称')}")
        print(f"    简码={s.get('商家简码')}  账号={s.get('主账号')}  绑定手机={s.get('绑定号码')}  采销={s.get('采销')}")
        print(f"    加库存: {s.get('加库存链接')}")
        print(f"    限区域: {s.get('限区域链接')}")
        if args.with_password:
            print(f"    密码: {s.get('密码')}")
        print()
    print(f"共 {len(shops)} 家店铺。")


if __name__ == "__main__":
    main()
