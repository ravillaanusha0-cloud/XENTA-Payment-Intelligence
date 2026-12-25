PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    city TEXT NOT NULL,
    signup_date TEXT NOT NULL,
    acquisition_channel TEXT NOT NULL
        CHECK (acquisition_channel IN ('Organic','Paid Search','Referral','Social','Partner')),
    customer_status TEXT NOT NULL DEFAULT 'active'
        CHECK (customer_status IN ('active','inactive','suspended'))
) STRICT;

CREATE TABLE IF NOT EXISTS merchants (
    merchant_id INTEGER PRIMARY KEY,
    merchant_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    city TEXT NOT NULL,
    created_at TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    merchant_id INTEGER NOT NULL,
    transaction_ts TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    currency TEXT NOT NULL DEFAULT 'INR' CHECK (currency = 'INR'),
    payment_method TEXT NOT NULL
        CHECK (payment_method IN ('UPI','Card','Net Banking','Wallet')),
    status TEXT NOT NULL
        CHECK (status IN ('success','failed','pending','refunded')),
    failure_reason TEXT,
    device_type TEXT NOT NULL CHECK (device_type IN ('Android','iOS','Web')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id),
    CHECK ((status = 'failed' AND failure_reason IS NOT NULL)
        OR (status <> 'failed' AND failure_reason IS NULL))
) STRICT;

CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    plan_name TEXT NOT NULL CHECK (plan_name IN ('Basic','Plus','Premium')),
    monthly_price_paise INTEGER NOT NULL CHECK (monthly_price_paise >= 0),
    start_date TEXT NOT NULL,
    end_date TEXT,
    status TEXT NOT NULL CHECK (status IN ('active','cancelled','expired')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CHECK (end_date IS NULL OR end_date >= start_date)
) STRICT;

CREATE TABLE IF NOT EXISTS events (
    event_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    event_ts TEXT NOT NULL,
    event_name TEXT NOT NULL
        CHECK (event_name IN ('app_open','payment_started','payment_completed','add_beneficiary','view_statement','support_contact')),
    session_id TEXT NOT NULL,
    properties_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CHECK (json_valid(properties_json))
) STRICT;

CREATE TABLE IF NOT EXISTS audit_log (
    audit_id INTEGER PRIMARY KEY,
    table_name TEXT NOT NULL,
    record_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    changed_at TEXT NOT NULL DEFAULT (datetime('now')),
    details TEXT
);
