-- 中台口径视图（换机器/新库时先跑本文件，verify 依赖它们）
-- 创建：2026-12-14　口径归位改造

-- 1) v37 行金额：一单多 SKU 拆行后的行金额，不是去重订单额
--    用途：与 FY 正向聚合比对（差额 7,717,936.19 待 05 逐条核：中铁 571 剔除 / paper 45 行 / 客户缺失）
--    禁止：当作净额；禁止与 backend 口径相加；禁止乘订单数
DROP VIEW IF EXISTS v_src_v37_rows;
CREATE VIEW v_src_v37_rows AS
SELECT ROUND(SUM(amount), 2)                                   AS row_amt,
       COUNT(*)                                               AS rows_all,
       ROUND(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END), 2) AS pos_amt
FROM v37_orders;

-- 2) 红冲扣减项：orders 交易明细里的负向行
--    净额 = FY 正向聚合（snapshot.fy_month_customers） + 本视图 negative
DROP VIEW IF EXISTS v_src_orders_neg;
CREATE VIEW v_src_orders_neg AS
SELECT ROUND(SUM(amt), 2) AS negative,
       COUNT(*)           AS neg_rows
FROM orders
WHERE amt < 0;

-- 3) 净额定义（写进 SQL，不写在 md 里）
--    净额 = 正向合计 + 负向合计；负向即红冲冲账行，计入合计、不剔除
--    注意：正向来自 snapshot.fy_month_customers 按客户×月聚合，与 v_src_v37_rows 差 7.72M，
--    在两口径打通前，任何"合计/总计"展示都不得把两者混用（verify G4 会拦）
