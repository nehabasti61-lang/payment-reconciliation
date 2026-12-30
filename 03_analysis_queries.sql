-- Q1 (easy): payment success rate per merchant
SELECT m.merchant_name,
       COUNT(*) AS attempts,
       ROUND(100.0 * COUNT(*) FILTER (WHERE p.status = 'succeeded')
             / NULLIF(COUNT(*), 0), 2) AS success_rate_pct
FROM payments p JOIN merchants m USING (merchant_id)
GROUP BY m.merchant_name
ORDER BY success_rate_pct
LIMIT 10;
-- Q2 (easy): reconciliation summary
SELECT result, COUNT(*) AS cases, SUM(diff_paise) / 100.0 AS diff_rupees
FROM v_reconciliation
GROUP BY result
ORDER BY cases DESC;
-- Q3 (intermediate): top 3 merchants by volume in each month
WITH monthly AS (
    SELECT DATE_TRUNC('month', created_at)::date AS month, merchant_id,
           SUM(amount_paise) / 100.0 AS volume_rupees
    FROM payments WHERE status = 'succeeded'
    GROUP BY 1, 2
),
ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY month
                                 ORDER BY volume_rupees DESC) AS rnk
    FROM monthly
)
SELECT * FROM ranked WHERE rnk <= 3 ORDER BY month, rnk;
-- Q4 (intermediate): day-over-day change and running total of volume
WITH daily AS (
    SELECT created_at::date AS day, SUM(amount_paise) / 100.0 AS volume
    FROM payments WHERE status = 'succeeded'
    GROUP BY 1
)
SELECT day, volume,
       volume - LAG(volume) OVER (ORDER BY day) AS change_vs_previous_day,
       SUM(volume) OVER (ORDER BY day) AS running_total
FROM daily ORDER BY day;
-- Q5 (advanced): likely double charges (same merchant and amount within 60 s)
WITH x AS (
    SELECT payment_id, merchant_id, amount_paise, created_at,
           LAG(created_at) OVER (PARTITION BY merchant_id, amount_paise
                                 ORDER BY created_at) AS previous_at
    FROM payments WHERE status = 'succeeded'
)
SELECT * FROM x
WHERE created_at - previous_at <= INTERVAL '60 seconds';
