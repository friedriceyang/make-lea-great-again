# -*- coding: utf-8 -*-
import io, sys, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\FY26业绩分析_20261130"
# 月度正向（万/笔），来自 fy26_repurchase.json
rep = json.load(open(os.path.join(OUT,"fy26_repurchase.json"),encoding="utf-8"))
m = rep["monthly"]
sep_oct_amt = (m["2026-09"]["amt_wan"]+m["2026-10"]["amt_wan"])/2
sep_oct_rows = (m["2026-09"]["rows"]+m["2026-10"]["rows"])/2
last3_amt = rep["last3_avg_wan"]; last3_rows = rep["last3_avg_rows"]
# 11月未满月(截至28日)日均外推
nov = m["2026-11"]
nov_days = 28
opt_amt = round(nov["amt_wan"]/nov_days*31,2)
opt_rows = round(nov["rows"]/nov_days*31)
print("9-10月完整月均: %.2f万 / %.0f笔" % (sep_oct_amt, sep_oct_rows))
print("近三月月均: %.2f万 / %.0f笔" % (last3_amt, last3_rows))
print("11月日均外推全月(乐观上限): %.2f万 / %.0f笔" % (opt_amt, opt_rows))
forecast = {
  "basis": "基于 FY26 明细 2026-04~11 正向成交；11月截至11-28未满月",
  "scenarios": {
    "保守(9-10完整月均)": {"amt_wan": round(sep_oct_amt,2), "rows": round(sep_oct_rows)},
    "中性(近三月月均)": {"amt_wan": last3_amt, "rows": last3_rows},
    "乐观(11月日均×31天上限)": {"amt_wan": opt_amt, "rows": opt_rows},
  },
  "assumptions": [
    "头部客户复购节奏延续，无大额流失或新增大单",
    "不考虑成本/毛利，预测仅为成交额区间",
    "无上年同期与年度目标，不计算完成率",
  ],
  "confidence": "低-中：样本仅8个月且末月未满月，季节性与预算周期未验证",
  "note": "预测为外推区间，非实绩；12月实际以后台订单与台账为准"
}
json.dump(forecast, open(os.path.join(OUT,"fy26_forecast.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved fy26_forecast.json")
