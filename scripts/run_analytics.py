from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.database import connect

conn = connect()
queries = {
    "Monthly payment performance": """
        SELECT * FROM v_monthly_payment_performance ORDER BY month DESC LIMIT 12
    """,
    "Top 10 customers by successful payment value": """
        SELECT c.full_name, ROUND(SUM(t.amount_paise)/100.0,2) AS successful_value_inr
        FROM customers c JOIN transactions t USING(customer_id)
        WHERE t.status='success'
        GROUP BY c.customer_id ORDER BY successful_value_inr DESC LIMIT 10
    """,
    "Payment methods": """
        SELECT payment_method, COUNT(*) attempts,
        ROUND(100.0*SUM(status='success')/COUNT(*),2) success_rate_pct
        FROM transactions GROUP BY payment_method ORDER BY attempts DESC
    """,
    "Database query plan": """
        EXPLAIN QUERY PLAN
        SELECT * FROM transactions WHERE customer_id=10
        AND transaction_ts >= '2025-01-01' ORDER BY transaction_ts
    """
}
for title, sql in queries.items():
    print("\\n" + "="*75 + "\\n" + title + "\\n" + "="*75)
    for row in conn.execute(sql):
        print(dict(row))
print("\\nSQLite version:", conn.execute("SELECT sqlite_version()").fetchone()[0])
print("Integrity check:", conn.execute("PRAGMA integrity_check").fetchone()[0])
conn.close()
