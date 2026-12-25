-- 1. Monthly payment performance using conditional aggregation.
SELECT substr(transaction_ts, 1, 7) AS month,
       COUNT(*) AS attempts,
       SUM(CASE WHEN status='success' THEN 1 ELSE 0 END) AS successes,
       ROUND(100.0 * SUM(CASE WHEN status='success' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(*),0), 2) AS success_rate_pct
FROM transactions
GROUP BY month ORDER BY month;

-- 2. Top customers by successful payment value (CTE + JOIN).
WITH customer_value AS (
    SELECT customer_id,
           SUM(CASE WHEN status='success' THEN amount_paise ELSE 0 END) AS value_paise
    FROM transactions GROUP BY customer_id
)
SELECT c.customer_id, c.full_name, cv.value_paise
FROM customer_value cv JOIN customers c USING(customer_id)
ORDER BY cv.value_paise DESC LIMIT 10;

-- 3. Rank customers within each city (window function).
WITH spend AS (
    SELECT c.customer_id, c.full_name, c.city,
           SUM(CASE WHEN t.status='success' THEN t.amount_paise ELSE 0 END) AS spend_paise
    FROM customers c LEFT JOIN transactions t USING(customer_id)
    GROUP BY c.customer_id
)
SELECT *, DENSE_RANK() OVER (PARTITION BY city ORDER BY spend_paise DESC) AS city_rank
FROM spend;

-- 4. Month-over-month revenue movement (LAG).
WITH monthly AS (
    SELECT substr(transaction_ts,1,7) AS month,
           SUM(CASE WHEN status='success' THEN amount_paise ELSE 0 END) AS revenue_paise
    FROM transactions GROUP BY month
)
SELECT month, revenue_paise,
       LAG(revenue_paise) OVER (ORDER BY month) AS previous_month_paise,
       revenue_paise - LAG(revenue_paise) OVER (ORDER BY month) AS change_paise
FROM monthly ORDER BY month;

-- 5. Running cumulative successful transaction value.
WITH daily AS (
    SELECT date(transaction_ts) AS day,
           SUM(CASE WHEN status='success' THEN amount_paise ELSE 0 END) AS value_paise
    FROM transactions GROUP BY date(transaction_ts)
)
SELECT day, value_paise,
       SUM(value_paise) OVER (ORDER BY day ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
           AS cumulative_value_paise
FROM daily ORDER BY day;

-- 6. Customers whose successful payment value is above the overall customer average.
WITH customer_spend AS (
    SELECT customer_id,
           SUM(CASE WHEN status='success' THEN amount_paise ELSE 0 END) AS spend_paise
    FROM transactions GROUP BY customer_id
)
SELECT * FROM customer_spend
WHERE spend_paise > (SELECT AVG(spend_paise) FROM customer_spend)
ORDER BY spend_paise DESC;

-- 7. Payment funnel from event activity.
SELECT event_name, COUNT(*) AS event_count,
       COUNT(DISTINCT customer_id) AS unique_customers
FROM events GROUP BY event_name ORDER BY event_count DESC;

-- 8. Simple cohort table: signup cohort month and active transaction month.
WITH customer_months AS (
    SELECT DISTINCT customer_id, substr(transaction_ts,1,7) AS activity_month
    FROM transactions WHERE status='success'
),
cohorts AS (
    SELECT customer_id, substr(signup_date,1,7) AS cohort_month
    FROM customers
)
SELECT c.cohort_month, cm.activity_month,
       CAST((CAST(substr(cm.activity_month,1,4) AS INTEGER) * 12
            + CAST(substr(cm.activity_month,6,2) AS INTEGER))
          - (CAST(substr(c.cohort_month,1,4) AS INTEGER) * 12
            + CAST(substr(c.cohort_month,6,2) AS INTEGER)) AS INTEGER) AS month_number,
       COUNT(DISTINCT cm.customer_id) AS active_customers
FROM customer_months cm JOIN cohorts c USING(customer_id)
GROUP BY c.cohort_month, cm.activity_month
ORDER BY c.cohort_month, cm.activity_month;

-- 9. Anti-join: customers who have never completed a successful payment.
SELECT c.customer_id, c.full_name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM transactions t
    WHERE t.customer_id = c.customer_id AND t.status = 'success'
);

-- 10. Recursive CTE example: generate month offsets 0 through 11.
WITH RECURSIVE month_offsets(n) AS (
    SELECT 0
    UNION ALL SELECT n + 1 FROM month_offsets WHERE n < 11
)
SELECT n FROM month_offsets;
