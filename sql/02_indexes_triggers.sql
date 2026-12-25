CREATE INDEX IF NOT EXISTS idx_transactions_customer_ts
    ON transactions(customer_id, transaction_ts);
CREATE INDEX IF NOT EXISTS idx_transactions_status_ts
    ON transactions(status, transaction_ts);
CREATE INDEX IF NOT EXISTS idx_transactions_merchant
    ON transactions(merchant_id);
CREATE INDEX IF NOT EXISTS idx_events_customer_ts
    ON events(customer_id, event_ts);
CREATE INDEX IF NOT EXISTS idx_customers_signup
    ON customers(signup_date);
CREATE INDEX IF NOT EXISTS idx_subscriptions_customer_status
    ON subscriptions(customer_id, status);

CREATE TRIGGER IF NOT EXISTS trg_transaction_insert_audit
AFTER INSERT ON transactions
BEGIN
    INSERT INTO audit_log(table_name, record_id, action, details)
    VALUES ('transactions', NEW.transaction_id, 'INSERT',
            'status=' || NEW.status || '; amount_paise=' || NEW.amount_paise);
END;

CREATE TRIGGER IF NOT EXISTS trg_transaction_status_audit
AFTER UPDATE OF status ON transactions
WHEN OLD.status <> NEW.status
BEGIN
    INSERT INTO audit_log(table_name, record_id, action, details)
    VALUES ('transactions', NEW.transaction_id, 'STATUS_UPDATE',
            OLD.status || ' -> ' || NEW.status);
END;

-- FTS5 is optional at runtime; the generator attempts to create this virtual table.
