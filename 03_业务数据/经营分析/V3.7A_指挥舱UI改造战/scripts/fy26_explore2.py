# -*- coding: utf-8 -*-
import openpyxl, io, sys, collections, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
P = r"D:\WXWork\1688857833560494\Cache\File\2026-11\杨帆客户_FY26交易数据_剔平台链融_按2.0表_更新至20261130.xlsx"
wb = openpyxl.load_workbook(P, read_only=True, data_only=True)
ws = wb['交易明细']
rows = list(ws.iter_rows(min_row=6, values_only=True))
print("明细数据行:", len(rows))
# 列: 客户名称,客户编码,业务日期,订单编号,产品一级,产品二级,单据来源,销售员,金额
sales = collections.Counter()
cust = collections.Counter()
dates = []
amt_neg = 0; amt_neg_amt = 0.0
amt_pos = 0; amt_pos_amt = 0.0
n_blank = 0
for r in rows:
    name, code, dt, oid, l1, l2, src, sp, amt = (list(r)+[None]*9)[:9]
    if name is None and code is None and amt is None:
        n_blank += 1; continue
    sales[sp] += 1
    cust[(name, code)] += 1
    if isinstance(dt, (datetime.datetime, datetime.date)):
        dates.append(dt)
    elif dt is not None:
        dates.append(str(dt))
    try:
        a = float(amt)
    except:
        a = 0.0
    if a < 0: amt_neg += 1; amt_neg_amt += a
    else: amt_pos += 1; amt_pos_amt += a
print("空行:", n_blank)
print("\n销售员分布:", dict(sales))
print("\n客户数:", len(cust))
print("\nRDC 相关客户:")
for (n, c), k in cust.items():
    if n and 'RDC' in str(n):
        print("  ", n, c, k)
print("\n日期类型样例:", [type(d).__name__ for d in dates[:3]], "min:", min(str(d) for d in dates), "max:", max(str(d) for d in dates))
print("\n正向行数/金额:", amt_pos, round(amt_pos_amt,2))
print("负向行数/金额:", amt_neg, round(amt_neg_amt,2))
# 汇总表客户数
ws2 = wb['交易汇总']
srows = list(ws2.iter_rows(min_row=6, values_only=True))
srows = [r for r in srows if r[0] is not None]
print("\n汇总表客户行:", len(srows))
wb.close()
