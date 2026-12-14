# -*- coding: utf-8 -*-
"""05杨炒锅 · 11月业绩汇总台账（Excel）"""
import os, json
import pandas as pd

W = r"D:\makeleagreatagain\03_业务数据\数据台账\20261130_数据核验"
J = os.path.join(W, "核验底稿", "11月业绩汇总.json")
XLSX = os.path.join(W, "11月业绩汇总_杨炒锅_202611.xlsx")
R = json.load(open(J, encoding="utf-8"))

总览 = [
    {"指标": "统计区间", "数值": "2026-11-01 ~ 11-28（未满月）", "口径": "销售员=杨帆"},
    {"指标": "总行数", "数值": R["11月"]["行数"], "口径": "含红冲"},
    {"指标": "正向笔数 / 金额", "数值": f'{R["11月"]["正向笔数"]} 笔 / {R["11月"]["正向金额_万"]} 万', "口径": "amt≥0"},
    {"指标": "红冲", "数值": f'{R["11月"]["红冲笔数"]} 笔 / {R["11月"]["红冲金额_元"]:.2f} 元', "口径": "amt<0"},
    {"指标": "净额", "数值": f'{R["11月"]["净额_万"]} 万', "口径": "正向+红冲"},
    {"指标": "成交客户", "数值": f'{R["11月"]["客户数"]} 户（46 户有正向）', "口径": "客户编码去重"},
    {"指标": "客单价", "数值": f'{R["11月"]["客单价_元"]} 元', "口径": "正向金额÷正向笔数"},
    {"指标": "日均", "数值": f'{R["11月"]["日均单"]} 单 / {R["11月"]["日均金额_万"]} 万', "口径": "÷28 天"},
    {"指标": "单笔中位数 / 最大 / 最小", "数值": f'{R["11月"]["单笔中位数_元"]} / {R["11月"]["单笔最大_元"]:.0f} / {R["11月"]["单笔最小_元"]}', "口径": "正向"},
    {"指标": "千元以下单占比", "数值": f'{R["11月"]["千元以下单占比"]}%', "口径": "正向笔数"},
    {"指标": "万元以上单", "数值": f'{R["11月"]["万元以上单数量"]} 单 / {R["11月"]["万元以上单金额_万"]} 万', "口径": "正向"},
    {"指标": "环比 10 月", "数值": f'笔数 +{273}，金额 +{R["环比"]["11月vs10月_金额增幅%"]}%，户数 +9，客单价 -7.4%', "口径": "正向"},
    {"指标": "9-11 月合计 vs 4-8 月合计", "数值": f'{R["环比"]["9-11月合计_万"]} 万 vs 612.98 万（正向口径）', "口径": "正向"},
    {"指标": "数据质量", "数值": "1 笔红冲；1 组重复单号（XCZP20261126000010，2 户 1,012.80 元，已核为非重复下单）；无占位客户名", "口径": "逐行检查"},
]

with pd.ExcelWriter(XLSX, engine="openpyxl") as w:
    pd.DataFrame(总览).to_excel(w, sheet_name="01_11月总览", index=False)
    pd.DataFrame(R["月度趋势"]).to_excel(w, sheet_name="02_FY26月度趋势", index=False)
    pd.read_csv(os.path.join(W, "核验底稿", "11月_客户明细.csv"), encoding="utf-8-sig").to_excel(w, sheet_name="03_客户明细46户", index=False)
    pd.DataFrame(R["来源"]).to_excel(w, sheet_name="04_来源结构", index=False)
    pd.DataFrame(R["产品二级"]).to_excel(w, sheet_name="05_品类结构", index=False)
    pd.read_csv(os.path.join(W, "核验底稿", "11月_按日节奏.csv"), encoding="utf-8-sig").to_excel(w, sheet_name="06_按日节奏", index=False)
    pd.read_csv(os.path.join(W, "核验底稿", "11月_大额单TOP10.csv"), encoding="utf-8-sig").to_excel(w, sheet_name="07_大额单TOP10", index=False)

from openpyxl import load_workbook
wb = load_workbook(XLSX)
for ws in wb.worksheets:
    for col in ws.columns:
        L = max((len(str(c.value)) for c in col if c.value is not None), default=8)
        ws.column_dimensions[col[0].column_letter].width = min(max(10, L*1.6), 55)
    ws.freeze_panes = "A2"
wb.save(XLSX)
print("OK", XLSX, os.path.getsize(XLSX))
