-- 中台口径视图（换机器/新库时先跑本文件，verify 依赖它们）
-- 创建：2026-12-14　口径归位改造

-- 1) v37 全表行金额：一单多 SKU 拆行后的行求和 = 【重复计数】
--    根因（2026-12-14 已核清，见 reports/口径核实_20261214.md）：
--      一单多 SKU 时，整单金额被重复写到每一行（30 行单 30 个相同 amount）。
--      全表 sum = 20,944,677.96，比正确的去重整单额 13,226,741.77 多 7,717,936.19，
--      多出的部分恰好是 585 个重复行的重复金额。
--    用途：仅作审计对照，禁止当业绩、禁止与任何数字相加、禁止乘订单数。
--    正确口径见下方【4) 去重整单额】。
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

-- 4) 去重整单额：唯一正确的订单金额口径（对外引用业绩用这个）
--    与 FY 正向聚合（snapshot.fy_month_customers）完全一致，差 0.00
--    2026-12-14 复算：2108 单 / 13,226,741.77
DROP VIEW IF EXISTS v_orders_dedup;
CREATE VIEW v_orders_dedup AS
SELECT COUNT(*)                 AS orders,
       ROUND(SUM(a), 2)         AS dedup_amt
FROM (SELECT amount AS a FROM v37_orders GROUP BY order_code);

-- 5) 拆行金额不一致的待核单（源数据缺陷，SKU/status/批次全空）
--    22 单全部 JW军网·友商军采，行和 1,357,080.02 vs 首行 742,843.10，区间 614,236.92
--    判定前按任意一行取值，禁止并入任何汇总
DROP VIEW IF EXISTS v_dedup_ambiguous;
CREATE VIEW v_dedup_ambiguous AS
SELECT order_code,
       COUNT(*)     AS rows_cnt,
       SUM(amount)  AS sum_amt,
       MAX(amount)  AS max_amt
FROM v37_orders
GROUP BY order_code
HAVING COUNT(DISTINCT amount) > 1;
