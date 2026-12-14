# -*- coding: utf-8 -*-
"""25 C 表追加 E-16：类型判定覆盖率未达 90%（csv + md 双版本同步）。"""
import sys, io, os, json
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from common import OUT_DIR

rj = json.load(open(os.path.join(OUT_DIR, "metrics_rejudge.json"), encoding="utf-8"))
C_PATH = os.path.join(OUT_DIR, "C_异常清单.csv")
C = pd.read_csv(C_PATH, dtype=str).fillna("")

row = {
    "异常项ID": "E-16",
    "类别": "类型判定覆盖率未达 90%",
    "涉及主体/订单": "29 户无法判定：21 户在 v37_orders 无收货地址且无工商摘要；8 户地址矛盾或性质不明（S-029/S-034/S-042/S-043/S-046/S-049/S-062/S-064）",
    "金额影响": f"{rj['无法判定金额(万元)']} 万元（77 户口径无法判定 29 户）",
    "证据": f"89 户口径实质判定 {rj['89户口径_实质判定户数']}/89＝{rj['89户口径_覆盖率%']}%；77 户口径 {rj['77户口径_实质判定户数']}/77＝{rj['77户口径_覆盖率%']}%；90% 线 77×90%≈69.3 需 70 户，差 {rj['77口径差距户数']} 户；复算见 metrics_rejudge.json 与 scripts/24_rejudge_unknown.py",
    "处理建议": "申请外部工商核验授权（gsxt 登记原文/经营范围）或由内部客户档案补收货单位性质；02杨炒粉牵头逐条核验、05杨炒锅补主数据档案，2026-12-05 前分批回流；证据补齐前不凭字号/单一收货点硬定类型，无法判定不计入已完成判定",
}
if "E-16" not in set(C["异常项ID"]):
    C = pd.concat([C, pd.DataFrame([row])], ignore_index=True)
C.to_csv(C_PATH, index=False, encoding="utf-8-sig")

md_path = os.path.join(OUT_DIR, "C_主体异常清单.md")
md = open(md_path, encoding="utf-8").read()
if "E-16" not in md:
    md += (
        "\n## E-16｜类型判定覆盖率未达 90%\n\n"
        f"- **涉及主体/订单**：29 户无法判定：21 户在 v37_orders 无收货地址且无工商摘要；8 户地址矛盾或性质不明（S-029/S-034/S-042/S-043/S-046/S-049/S-062/S-064）\n"
        f"- **金额影响**：{rj['无法判定金额(万元)']} 万元（77 户口径无法判定 29 户）\n"
        f"- **证据**：89 户口径实质判定 {rj['89户口径_实质判定户数']}/89＝{rj['89户口径_覆盖率%']}%；77 户口径 {rj['77户口径_实质判定户数']}/77＝{rj['77户口径_覆盖率%']}%；90% 线 77×90%≈69.3 需 70 户，差 {rj['77口径差距户数']} 户；复算见 metrics_rejudge.json 与 scripts/24_rejudge_unknown.py\n"
        "- **处理建议**：申请外部工商核验授权（gsxt 登记原文/经营范围）或由内部客户档案补收货单位性质；02杨炒粉牵头逐条核验、05杨炒锅补主数据档案，2026-12-05 前分批回流；证据补齐前不凭字号/单一收货点硬定类型，无法判定不计入已完成判定\n"
    )
    open(md_path, "w", encoding="utf-8").write(md)
print("E-16 已追加，C 表现有", len(C), "项")
