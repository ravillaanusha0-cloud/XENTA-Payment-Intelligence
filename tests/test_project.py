
import sqlite3
import pytest

from src.database import connect, execute_sql_file, ROOT


@pytest.fixture
def db(tmp_path):
    """Create and initialize an isolated test database."""

    db_path = tmp_path / "test.db"
    conn = connect(db_path)

    execute_sql_file(conn, ROOT / "sql" / "01_schema.sql")
    execute_sql_file(conn, ROOT / "sql" / "02_indexes_triggers.sql")
    execute_sql_file(conn, ROOT / "sql" / "03_views.sql")

    # Insert test customer
    conn.execute("""
        INSERT INTO customers (
            full_name,
            email,
            city,
            signup_date,
            acquisition_channel
        )
        VALUES (
            'Test Customer',
            'test@example.com',
            'Bengaluru',
            '2025-01-01',
            'Organic'
        )
    """)

    # Insert test merchant
    conn.execute("""
        INSERT INTO merchants (
            merchant_name,
            category,
            city,
            created_at
        )
        VALUES (
            'Test Merchant',
            'Retail',
            'Bengaluru',
            '2025-01-01'
        )
    """)

    conn.commit()

    yield conn

    conn.close()


def test_database_connection(db):
    """Verify database connectivity."""

    result = db.execute("SELECT 1").fetchone()

    assert result[0] == 1


def test_customer_insert(db):
    """Verify customer insertion."""

    customer = db.execute("""
        SELECT *
        FROM customers
        WHERE email = 'test@example.com'
    """).fetchone()

    assert customer is not None
    assert customer["full_name"] == "Test Customer"
    assert customer["city"] == "Bengaluru"


def test_transaction_insert(db):
    """Verify successful transaction insertion."""

    db.execute("""
        INSERT INTO transactions (
            customer_id,
            merchant_id,
            transaction_ts,
            amount_paise,
            payment_method,
            status,
            device_type
        )
        VALUES (
            1,
            1,
            '2025-01-15 10:00:00',
            50000,
            'UPI',
            'success',
            'Android'
        )
    """)

    db.commit()

    transaction = db.execute("""
        SELECT *
        FROM transactions
    """).fetchone()

    assert transaction is not None
    assert transaction["amount_paise"] == 50000
    assert transaction["status"] == "success"
    assert transaction["payment_method"] == "UPI"


def test_invalid_transaction_rejected(db):
    """Verify that negative transaction amounts are rejected."""

    with pytest.raises(sqlite3.IntegrityError):
        db.execute("""
            INSERT INTO transactions (
                customer_id,
                merchant_id,
                transaction_ts,
                amount_paise,
                payment_method,
                status,
                device_type
            )
            VALUES (
                1,
                1,
                '2025-01-15 10:00:00',
                -100,
                'UPI',
                'success',
                'Android'
            )
        """)


def test_monthly_view(db):
    """Verify monthly payment performance calculations."""

    # Insert a failed transaction with its mandatory failure reason
    db.execute("""
        INSERT INTO transactions (
            customer_id,
            merchant_id,
            transaction_ts,
            amount_paise,
            payment_method,
            status,
            failure_reason,
            device_type
        )
        VALUES (
            1,
            1,
            '2025-02-02 10:00:00',
            25000,
            'Card',
            'failed',
            'issuer_unavailable',
            'Web'
        )
    """)

    db.commit()

    row = db.execute("""
        SELECT *
        FROM v_monthly_payment_performance
        WHERE month = '2025-02'
    """).fetchone()

    assert row is not None
    assert row["attempts"] == 1
    assert row["successes"] == 0
    assert row["failures"] == 1
    assert row["success_rate_pct"] == 0.0
