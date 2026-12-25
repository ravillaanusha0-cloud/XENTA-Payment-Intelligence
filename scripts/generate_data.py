import argparse, json, random, sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.database import connect, execute_sql_file

CITIES = ["Bengaluru","Mumbai","Delhi","Hyderabad","Chennai","Pune","Kochi","Kolkata"]
CHANNELS = ["Organic","Paid Search","Referral","Social","Partner"]
METHODS = ["UPI","Card","Net Banking","Wallet"]
DEVICES = ["Android","iOS","Web"]
FAILURES = ["insufficient_funds","issuer_unavailable","authentication_failed","limit_exceeded"]
EVENTS = ["app_open","payment_started","payment_completed","add_beneficiary","view_statement","support_contact"]
MERCHANTS = [
    ("QuickCart","E-commerce"),("Metro Mobility","Transport"),("FreshBasket","Groceries"),
    ("StreamBox","Entertainment"),("CloudDesk","Software"),("CarePlus","Healthcare"),
    ("Cafe Avenue","Food"),("StyleHub","Fashion"),("EduLearn","Education"),("TravelNest","Travel")
]

def main():
    parser = argparse.ArgumentParser(description="Generate reproducible synthetic payment analytics data.")
    parser.add_argument("--customers", type=int, default=1000)
    parser.add_argument("--transactions", type=int, default=12000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.customers < 1 or args.transactions < 1:
        parser.error("customers and transactions must be positive integers")
    random.seed(args.seed)
    db = ROOT / "data" / "customer_intelligence.db"
    if db.exists():
        db.unlink()
    conn = connect(db)
    for name in ["01_schema.sql", "02_indexes_triggers.sql", "03_views.sql"]:
        execute_sql_file(conn, ROOT / "sql" / name)

    start = datetime(2024, 1, 1)
    now = datetime(2025, 12, 31, 23, 59, 59)
    with conn:
        conn.executemany(
            "INSERT INTO merchants(merchant_name,category,city,created_at) VALUES(?,?,?,?)",
            [(m,c,random.choice(CITIES),start.isoformat(sep=" ")) for m,c in MERCHANTS]
        )
        customers = []
        for i in range(1, args.customers + 1):
            signup = start + timedelta(days=random.randint(0, 650))
            customers.append((i, f"Customer {i:05d}", f"customer{i:05d}@example.test",
                              random.choice(CITIES), signup.date().isoformat(),
                              random.choice(CHANNELS), random.choices(
                                  ["active","inactive","suspended"], [0.82,0.15,0.03])[0]))
        conn.executemany("""INSERT INTO customers
            (customer_id,full_name,email,city,signup_date,acquisition_channel,customer_status)
            VALUES(?,?,?,?,?,?,?)""", customers)

        subscriptions = []
        for cid, *_ in customers:
            if random.random() < 0.32:
                plan = random.choice(["Basic","Plus","Premium"])
                price = {"Basic":49900,"Plus":99900,"Premium":199900}[plan]
                sdate = start + timedelta(days=random.randint(0,650))
                status = random.choices(["active","cancelled","expired"],[0.58,0.27,0.15])[0]
                edate = None if status == "active" else (sdate + timedelta(days=random.randint(30,400))).date().isoformat()
                subscriptions.append((cid,plan,price,sdate.date().isoformat(),edate,status))
        conn.executemany("""INSERT INTO subscriptions
            (customer_id,plan_name,monthly_price_paise,start_date,end_date,status)
            VALUES(?,?,?,?,?,?)""", subscriptions)

        tx_rows = []
        for tid in range(1, args.transactions + 1):
            cid = random.randint(1,args.customers)
            ts = start + timedelta(seconds=random.randint(0,int((now-start).total_seconds())))
            status = random.choices(["success","failed","pending","refunded"],[0.88,0.08,0.025,0.015])[0]
            reason = random.choice(FAILURES) if status == "failed" else None
            amount = random.randint(1500, 2500000)
            tx_rows.append((tid,cid,random.randint(1,len(MERCHANTS)),ts.isoformat(sep=" "),
                            amount,"INR",random.choice(METHODS),status,reason,random.choice(DEVICES)))
        conn.executemany("""INSERT INTO transactions
            (transaction_id,customer_id,merchant_id,transaction_ts,amount_paise,currency,
             payment_method,status,failure_reason,device_type)
            VALUES(?,?,?,?,?,?,?,?,?,?)""", tx_rows)

        event_rows = []
        for eid in range(1, max(args.transactions // 2, args.customers) + 1):
            cid = random.randint(1,args.customers)
            ts = start + timedelta(seconds=random.randint(0,int((now-start).total_seconds())))
            event = random.choice(EVENTS)
            props = json.dumps({"source":"synthetic","app_version":random.choice(["1.0","1.1","2.0"])})
            event_rows.append((eid,cid,ts.isoformat(sep=" "),event,f"sess-{random.randint(1,50000)}",props))
        conn.executemany("""INSERT INTO events
            (event_id,customer_id,event_ts,event_name,session_id,properties_json)
            VALUES(?,?,?,?,?,?)""", event_rows)

    # FTS5 is an optional SQLite extension. Core project works without it.
    try:
        conn.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS customer_search
                        USING fts5(full_name, email, content='customers', content_rowid='customer_id')""")
        conn.execute("INSERT INTO customer_search(customer_search) VALUES('rebuild')")
        conn.commit()
        print("FTS5 customer search enabled.")
    except Exception as exc:
        print(f"FTS5 unavailable; skipping optional full-text index: {exc}")

    print(f"Created {db}")
    print(f"Customers: {args.customers:,} | Transactions: {args.transactions:,} | Events: {len(event_rows):,}")
    print("Synthetic data generation completed.")
    conn.close()

if __name__ == "__main__":
    main()
