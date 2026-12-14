-- 炒炒军团 · 2026-12-02 中台入库验证 SQL（SQLite，只读）
-- 库：D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db
-- 口径：杨帆单人 G采通补齐批次（salespersonId=110）；12-02 进行中·非终值
-- 复跑：python scripts/verify_runner.py 或 sqlite3 ops.db < 本文件

-- Q1. v37_orders 2026-12 按来源：单量 / 金额（期望 JD 13 单 47,976.03；JW 7 单 103,478.93；合计 20 单 151,454.96）
SELECT source,
       COUNT(*)            AS order_cnt,
       ROUND(SUM(amount),2) AS amt
FROM v37_orders
WHERE period = '2026-12'
GROUP BY source
ORDER BY source;

-- Q2. v37_orders 2026-12 按日：12-01 期望 12 单 42,456.57；12-02 期望 8 单 108,998.39（进行中·非终值）
SELECT order_date,
       COUNT(*)            AS order_cnt,
       ROUND(SUM(amount),2) AS amt
FROM v37_orders
WHERE period = '2026-12'
GROUP BY order_date
ORDER BY order_date;

-- Q3. v37_orders 2026-12 状态分桶（完成 / 在途 / 已取消）
SELECT status,
       COUNT(*)            AS order_cnt,
       ROUND(SUM(amount),2) AS amt
FROM v37_orders
WHERE period = '2026-12'
GROUP BY status
ORDER BY order_cnt DESC;

-- Q4. 本次新增批次明细行核对：12-02 行是否带「进行中·非终值」标注
SELECT order_code, source, order_date, amount, status, status_code, batch_note
FROM v37_orders
WHERE order_date = '2026-12-02'
ORDER BY source, order_code;

-- Q5. backend_monthly 本次新增的独立标记批次行（未覆盖旧快照行）
SELECT period, source, order_cnt, ROUND(amt,2) AS amt,
       finished_cnt, ROUND(finished_amt,2) AS finished_amt,
       intransit_cnt, ROUND(intransit_amt,2) AS intransit_amt,
       canceled_cnt, ROUND(canceled_amt,2) AS canceled_amt,
       basis, updated_at
FROM backend_monthly
WHERE source LIKE '%杨帆补齐20261202'
ORDER BY period, source;

-- Q6. 历史已核验期（2026-04~2026-10）行数未被改动：应与写前基线一致
SELECT period,
       COUNT(*)            AS row_cnt,
       ROUND(SUM(amount),2) AS amt
FROM v37_orders
WHERE period <= '2026-10'
GROUP BY period
ORDER BY period;

-- Q7. 总览：三张关键表行数（写入后）
SELECT 'v37_orders'    AS table_name, COUNT(*) AS rows FROM v37_orders
UNION ALL SELECT 'orders',          COUNT(*) FROM orders
UNION ALL SELECT 'backend_monthly', COUNT(*) FROM backend_monthly;

-- Q8. legacy orders 表口径核对：仍只有 V3.1 交易明细，无本次 JW/JD 后台批次混入
SELECT period, channel, COUNT(*) AS row_cnt, ROUND(SUM(amt),2) AS amt
FROM orders
GROUP BY period, channel
ORDER BY period, channel;
