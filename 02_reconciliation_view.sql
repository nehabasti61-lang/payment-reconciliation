-- SIMULATED rule (not Stripe's): activity on day D is paid out on day D+2.
CREATE OR REPLACE VIEW v_reconciliation AS
WITH movements AS (
    SELECT merchant_id, created_at::date + 2 AS payout_date,
           amount_paise - fee_paise AS net_paise
    FROM payments WHERE status = 'succeeded'
    UNION ALL
    SELECT p.merchant_id, r.created_at::date + 2, -r.amount_paise
    FROM refunds r JOIN payments p USING (payment_id)
    UNION ALL
    SELECT p.merchant_id, d.opened_at::date + 2, -d.amount_paise
    FROM disputes d JOIN payments p USING (payment_id)
),
expected AS (
    SELECT merchant_id, payout_date, SUM(net_paise) AS expected_paise
    FROM movements GROUP BY merchant_id, payout_date
),
actual AS (
    SELECT merchant_id, payout_date,
           SUM(amount_paise) AS actual_paise, COUNT(*) AS payout_count
    FROM payouts GROUP BY merchant_id, payout_date
)
SELECT merchant_id, payout_date,
       COALESCE(e.expected_paise, 0) AS expected_paise,
       COALESCE(a.actual_paise, 0) AS actual_paise,
       COALESCE(a.actual_paise, 0) - COALESCE(e.expected_paise, 0) AS diff_paise,
       CASE
           WHEN a.payout_count > 1 THEN 'DUPLICATE_PAYOUT'
           WHEN e.merchant_id IS NULL THEN 'UNEXPECTED_PAYOUT'
           WHEN a.merchant_id IS NULL AND e.expected_paise <= 0
                                          THEN 'NEGATIVE_BALANCE'
           WHEN a.merchant_id IS NULL THEN 'MISSING_PAYOUT'
           WHEN a.actual_paise <> e.expected_paise THEN 'AMOUNT_MISMATCH'
           ELSE 'MATCHED'
       END AS result
FROM expected e
FULL OUTER JOIN actual a USING (merchant_id, payout_date);
