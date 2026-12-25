# Enterprise-Grade Customer Intelligence & Transaction Analytics System

A portfolio-ready analytics engineering project built around **SQLite + advanced SQL**.
It models a digital payments business and provides customer, transaction, retention,
revenue, and database-performance analysis.

## Features

- Relational SQLite schema with primary/foreign keys, `CHECK`, `UNIQUE`, and `NOT NULL` constraints.
- Reproducible synthetic data generation (customers, merchants, transactions, subscriptions, events).
- SQL analytics: joins, subqueries, CTEs, window functions, conditional aggregation, cohorts, retention, and revenue metrics.
- SQLite engineering: indexes, triggers, audit log, views, UPSERT, JSON1 checks, FTS5 search, WAL mode, and query-plan inspection.
- Streamlit dashboard with KPI cards and charts.
- Automated tests for integrity and analytical outputs.

> All records are synthetic. This project is for learning and portfolio demonstration, not real payment processing or fraud detection.

## Requirements

- Python 3.10+
- SQLite 3.35+ recommended (for modern SQL features; Python's bundled SQLite version is shown by `python -c "import sqlite3; print(sqlite3.sqlite_version)"`).

## Quick start (Windows PowerShell)

```powershell
cd enterprise_customer_intelligence
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\generate_data.py --customers 1000 --transactions 12000 --seed 42
python scripts\run_analytics.py
streamlit run app\streamlit_app.py
```

If PowerShell blocks activation, use Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

## Project structure

```text
enterprise_customer_intelligence/
├── app/
│   └── streamlit_app.py
├── data/
│   └── .gitkeep
├── docs/
│   ├── DATA_DICTIONARY.md
│   └── SQL_CONCEPT_MAP.md
├── reports/
│   └── .gitkeep
├── scripts/
│   ├── generate_data.py
│   └── run_analytics.py
├── sql/
│   ├── 01_schema.sql
│   ├── 02_indexes_triggers.sql
│   ├── 03_views.sql
│   └── 04_advanced_analytics.sql
├── src/
│   ├── __init__.py
│   └── database.py
├── tests/
│   └── test_project.py
├── .gitignore
└── requirements.txt
```

## Data model

- `customers`: customer profile and acquisition details.
- `merchants`: merchant business details.
- `transactions`: payment attempts and outcomes.
- `subscriptions`: customer subscription periods.
- `events`: product usage/activity events.
- `audit_log`: trigger-generated audit history.

Money is stored as integer **minor units (paise)** to avoid floating-point currency errors.
For INR display, divide paise by 100. Transaction status values are controlled by `CHECK`.

## Run tests

```powershell
python -m pytest -q
```

## Useful commands

```powershell
python scripts\run_analytics.py
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

The database is created at `data/customer_intelligence.db`. Delete it and rerun
`generate_data.py` to recreate the synthetic dataset.

## Suggested GitHub repository description

**An advanced SQLite analytics engineering project featuring customer intelligence,
payment transaction analysis, cohort retention, revenue metrics, database automation,
query optimisation, and an interactive Streamlit dashboard.**
