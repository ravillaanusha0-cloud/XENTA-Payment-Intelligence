CREATE VIEW IF NOT EXISTS v_customer_transaction_summary AS
SELECT c.customer_id, c.full_name, c.city, c.acquisition_channel,
       COUNT(t.transaction_id) AS total_attempts,
       SUM(CASE WHEN t.status = 'success' THEN 1 ELSE 0 END) AS successful_payments,
       COALESCE(SUM(CASE WHEN t.status IN ('success','refunded')
                         THEN t.amount_paise ELSE 0 END), 0) AS gross_processed_paise,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'success' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(t.transaction_id), 0), 2) AS success_rate_pct
FROM customers c
LEFT JOIN transactions t ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.full_name, c.city, c.acquisition_channel;

CREATE VIEW IF NOT EXISTS v_monthly_payment_performance AS
SELECT substr(transaction_ts, 1, 7) AS month,
       COUNT(*) AS attempts,
       SUM(status = 'success') AS successes,
       SUM(status = 'failed') AS failures,
       ROUND(100.0 * SUM(status = 'success') / NULLIF(COUNT(*), 0), 2) AS success_rate_pct,
       SUM(CASE WHEN status = 'success' THEN amount_paise ELSE 0 END) AS successful_value_paise
FROM transactions
GROUP BY substr(transaction_ts, 1, 7);
