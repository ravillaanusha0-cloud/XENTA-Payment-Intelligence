
from pathlib import Path
import sys
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.database import connect, DB_PATH

st.set_page_config(
    page_title="XENTA | Payment Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 2. DESIGN SYSTEM
# ============================================================

PURPLE = "#8855FF"
CYAN = "#27D9E8"
BLUE = "#527BFF"
PINK = "#E879F9"
GREEN = "#36D6A5"
RED = "#FF647C"
YELLOW = "#F4C76B"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #090D1C;
    --panel: #111831;
    --panel2: #151E3B;
    --purple: #8855FF;
    --cyan: #27D9E8;
    --text: #F4F5FF;
    --muted: #8993B2;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 78% 0%, rgba(80, 65, 170, .22), transparent 38%),
        radial-gradient(ellipse at 5% 90%, rgba(25, 110, 150, .10), transparent 35%),
        #090D1C;
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0B1022;
    border-right: 1px solid #20294A;
}

[data-testid="stSidebar"] > div:first-child {
    background: #0B1022;
}

.block-container {
    max-width: 1550px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #F4F5FF !important;
    font-weight: 700 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #19234A, #111831);
    border: 1px solid #28345D;
    border-radius: 15px;
    padding: 20px;
    min-height: 120px;
}

[data-testid="stMetricLabel"] {
    color: #A0AACB !important;
    font-size: 11px !important;
    letter-spacing: 1px;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 26px !important;
    font-weight: 800;
}

[data-testid="stMetricDelta"] {
    font-size: 12px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, #141D39, #10172E);
    border: 1px solid #26345B;
    border-radius: 16px;
    padding: 8px;
}

[data-testid="stRadio"] label {
    color: #AEB8D5;
}

[data-testid="stRadio"] label:hover {
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #9DA9C9;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(110deg, #7747EE, #9D65FF);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #A47BFF;
    color: white;
    border: none;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background: #151E3B;
    border-color: #34416B;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #28345D;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stTextInput"] input {
    background: #151E3B;
    color: white;
}

hr {
    border-color: #263252;
}

.hero-title {
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #FFFFFF;
}

.hero-subtitle, .section-note {
    color: #8993B2;
    font-size: 13px;
}

.eyebrow {
    color: #A78BFA;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.xenta-brand {
    font-size: 27px;
    font-weight: 800;
    color: white;
}

.xenta-brand span {
    color: #A78BFA;
}

.xenta-tag {
    color: #7784A9;
    font-size: 9px;
    letter-spacing: 2px;
}

.status-pill {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 20px;
    background: rgba(39, 217, 232, .10);
    color: #27D9E8;
    border: 1px solid rgba(39, 217, 232, .25);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. DATABASE HELPERS
# ============================================================

@st.cache_data(ttl=30)
def load_df(query, params=()):
    conn = connect()
    try:
        return pd.read_sql_query(query, conn, params=params)
    finally:
        conn.close()


@st.cache_data(ttl=30)
def get_table_names():
    conn = connect()
    try:
        rows = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """).fetchall()
        return [row["name"] for row in rows]
    finally:
        conn.close()


def money(value):
    return f"₹{float(value or 0):,.2f}"


def number(value):
    return f"{int(value or 0):,}"


def percentage(value):
    if pd.isna(value):
        return "0.00%"
    return f"{float(value):.2f}%"


def section_header(title, subtitle=None):
    st.markdown(f"## {title}")
    if subtitle:
        st.markdown(
            f'<div class="section-note">{subtitle}</div>',
            unsafe_allow_html=True
        )


def empty_state(message="No data available for the selected filters."):
    st.info(message)


def chart_layout(fig, height=340):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter",
            color="#AAB5D0",
            size=11
        ),
        margin=dict(l=15, r=15, t=35, b=15),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            orientation="h",
            y=-0.20
        ),
        hoverlabel=dict(
            bgcolor="#19234A",
            bordercolor=PURPLE,
            font_color="#FFFFFF"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="rgba(255,255,255,.08)"
    )

    fig.update_yaxes(
        gridcolor="rgba(255,255,255,.06)",
        zeroline=False
    )

    return fig


# ============================================================
# 4. DATABASE VALIDATION
# ============================================================

if not DB_PATH.exists():
    st.error("Database not found.")

    st.code(
        "python scripts/generate_data.py "
        "--customers 1000 --transactions 12000 --seed 42"
    )
    st.stop()

try:
    TABLES = get_table_names()

    REQUIRED_TABLES = {
        "customers",
        "merchants",
        "transactions"
    }

    if not REQUIRED_TABLES.issubset(set(TABLES)):
        st.error("Required database tables are missing.")
        st.stop()

except sqlite3.Error as error:
    st.error(f"Database connection error: {error}")
    st.stop()


# ============================================================
# 5. SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="xenta-brand">◈ <span>XENTA</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="xenta-tag">PAYMENT INTELLIGENCE PLATFORM</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown(
        '<span class="status-pill">● SYSTEM ONLINE</span>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("##### WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Executive Overview",
            "Payment Intelligence",
            "Customer Intelligence",
            "Merchant Analytics",
            "Transaction Explorer",
            "Advanced Analytics",
            "Reports & Exports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("##### GLOBAL FILTERS")

    status_options = load_df("""
        SELECT DISTINCT status
        FROM transactions
        ORDER BY status
    """)["status"].dropna().tolist()

    method_options = load_df("""
        SELECT DISTINCT payment_method
        FROM transactions
        ORDER BY payment_method
    """)["payment_method"].dropna().tolist()

    city_options = load_df("""
        SELECT DISTINCT city
        FROM customers
        ORDER BY city
    """)["city"].dropna().tolist()

    selected_status = st.multiselect(
        "Transaction status",
        status_options,
        default=status_options
    )

    selected_methods = st.multiselect(
        "Payment method",
        method_options,
        default=method_options
    )

    selected_cities = st.multiselect(
        "Customer city",
        city_options,
        default=city_options
    )

    st.divider()

    if st.button("↻ Refresh dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption("XENTA ANALYTICS • V1.0")


# ============================================================
# 6. GLOBAL SQL FILTERS
# ============================================================

conditions = []
filter_params = []

if selected_status:
    placeholders = ",".join(["?"] * len(selected_status))
    conditions.append(f"t.status IN ({placeholders})")
    filter_params.extend(selected_status)
else:
    conditions.append("1 = 0")

if selected_methods:
    placeholders = ",".join(["?"] * len(selected_methods))
    conditions.append(f"t.payment_method IN ({placeholders})")
    filter_params.extend(selected_methods)
else:
    conditions.append("1 = 0")

if selected_cities:
    placeholders = ",".join(["?"] * len(selected_cities))
    conditions.append(f"c.city IN ({placeholders})")
    filter_params.extend(selected_cities)
else:
    conditions.append("1 = 0")

WHERE = " AND ".join(conditions)

FILTERED = f"""
    FROM transactions t
    JOIN customers c
        ON t.customer_id = c.customer_id
    WHERE {WHERE}
"""


# ============================================================
# 7. GLOBAL HEADER
# ============================================================

st.markdown(
    '<div class="eyebrow">FINANCIAL DATA INTELLIGENCE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">Payment Intelligence</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'A unified view of customers, payments, merchants and transaction performance.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ============================================================
# 8. EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":

    section_header(
        "Executive overview",
        "Monitor your payment ecosystem and business performance."
    )

    kpis = load_df(f"""
        SELECT
            COUNT(*) AS attempts,
            SUM(t.status = 'success') AS successes,
            SUM(t.status = 'failed') AS failures,
            COALESCE(
                SUM(
                    CASE WHEN t.status = 'success'
                    THEN t.amount_paise ELSE 0 END
                ) / 100.0, 0
            ) AS successful_value,
            ROUND(
                100.0 * SUM(t.status = 'success') /
                NULLIF(COUNT(*), 0), 2
            ) AS success_rate
        {FILTERED}
    """, tuple(filter_params)).iloc[0]

    total_customers = load_df("""
        SELECT COUNT(*) AS total
        FROM customers
    """).iloc[0]["total"]

    cols = st.columns(5)

    cols[0].metric("TOTAL CUSTOMERS", number(total_customers))
    cols[1].metric("PAYMENT ATTEMPTS", number(kpis.attempts))
    cols[2].metric("SUCCESSFUL PAYMENTS", number(kpis.successes))
    cols[3].metric("SUCCESSFUL VALUE", money(kpis.successful_value))
    cols[4].metric("SUCCESS RATE", percentage(kpis.success_rate))

    st.write("")

    left, right = st.columns([1.55, 1])

    monthly = load_df(f"""
        SELECT
            substr(t.transaction_ts, 1, 7) AS month,
            COUNT(*) AS attempts,
            SUM(t.status = 'success') AS successes,
            ROUND(
                100.0 * SUM(t.status = 'success') /
                NULLIF(COUNT(*), 0), 2
            ) AS success_rate
        {FILTERED}
        GROUP BY substr(t.transaction_ts, 1, 7)
        ORDER BY month
    """, tuple(filter_params))

    with left:
        with st.container(border=True):
            section_header(
                "Payment performance",
                "Monthly payment success rate"
            )

            if not monthly.empty:
                fig = px.area(
                    monthly,
                    x="month",
                    y="success_rate",
                    markers=True
                )

                fig.update_traces(
                    line_color=CYAN,
                    fillcolor="rgba(39,217,232,.10)",
                    marker=dict(size=6)
                )

                st.plotly_chart(
                    chart_layout(fig, 330),
                    use_container_width=True
                )
            else:
                empty_state()

    methods = load_df(f"""
        SELECT
            t.payment_method,
            COUNT(*) AS attempts
        {FILTERED}
        GROUP BY t.payment_method
        ORDER BY attempts DESC
    """, tuple(filter_params))

    with right:
        with st.container(border=True):
            section_header(
                "Payment mix",
                "Distribution by payment method"
            )

            if not methods.empty:
                fig = px.pie(
                    methods,
                    names="payment_method",
                    values="attempts",
                    hole=.68,
                    color_discrete_sequence=[
                        PURPLE, CYAN, BLUE, PINK
                    ]
                )

                fig.update_traces(
                    textposition="outside",
                    textinfo="percent"
                )

                st.plotly_chart(
                    chart_layout(fig, 330),
                    use_container_width=True
                )
            else:
                empty_state()

    st.write("")

    left, right = st.columns(2)

    outcomes = load_df(f"""
        SELECT
            t.status,
            COUNT(*) AS total
        {FILTERED}
        GROUP BY t.status
        ORDER BY total DESC
    """, tuple(filter_params))

    with left:
        with st.container(border=True):
            section_header("Transaction outcomes")

            if not outcomes.empty:
                fig = px.bar(
                    outcomes,
                    x="status",
                    y="total",
                    color="status",
                    color_discrete_map={
                        "success": GREEN,
                        "failed": RED,
                        "pending": YELLOW,
                        "refunded": PURPLE
                    }
                )

                st.plotly_chart(
                    chart_layout(fig, 290),
                    use_container_width=True
                )
            else:
                empty_state()

    top_merchants = load_df(f"""
        SELECT
            m.merchant_name,
            COUNT(*) AS attempts,
            SUM(t.status = 'success') AS successes,
            ROUND(
                100.0 * SUM(t.status = 'success') /
                NULLIF(COUNT(*), 0), 2
            ) AS success_rate
        FROM transactions t
        JOIN customers c
            ON t.customer_id = c.customer_id
        JOIN merchants m
            ON t.merchant_id = m.merchant_id
        WHERE {WHERE}
        GROUP BY m.merchant_id, m.merchant_name
        ORDER BY successes DESC
        LIMIT 8
    """, tuple(filter_params))

    with right:
        with st.container(border=True):
            section_header("Top merchant performance")

            if not top_merchants.empty:
                fig = px.bar(
                    top_merchants,
                    x="successes",
                    y="merchant_name",
                    orientation="h",
                    color="success_rate",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                fig.update_layout(
                    yaxis={"categoryorder": "total ascending"}
                )

                st.plotly_chart(
                    chart_layout(fig, 290),
                    use_container_width=True
                )
            else:
                empty_state()

    st.write("")

    with st.container(border=True):
        section_header(
            "Recent transactions",
            "Latest activity in your payment ecosystem"
        )

        recent = load_df(f"""
            SELECT
                t.transaction_id,
                c.full_name AS customer,
                m.merchant_name AS merchant,
                t.transaction_ts,
                ROUND(t.amount_paise / 100.0, 2) AS amount_inr,
                t.payment_method,
                t.status
            FROM transactions t
            JOIN customers c
                ON t.customer_id = c.customer_id
            JOIN merchants m
                ON t.merchant_id = m.merchant_id
            WHERE {WHERE}
            ORDER BY t.transaction_ts DESC
            LIMIT 10
        """, tuple(filter_params))

        if not recent.empty:
            st.dataframe(
                recent,
                use_container_width=True,
                hide_index=True
            )
        else:
            empty_state()


# ============================================================
# 9. PAYMENT INTELLIGENCE
# ============================================================

elif page == "Payment Intelligence":

    section_header(
        "Payment intelligence",
        "Monitor payment reliability, volume and failure patterns."
    )

    payment_data = load_df(f"""
        SELECT
            t.payment_method,
            COUNT(*) AS attempts,
            SUM(t.status = 'success') AS successes,
            SUM(t.status = 'failed') AS failures,
            ROUND(
                100.0 * SUM(t.status = 'success') /
                NULLIF(COUNT(*), 0), 2
            ) AS success_rate,
            ROUND(
                SUM(
                    CASE WHEN t.status = 'success'
                    THEN t.amount_paise ELSE 0 END
                ) / 100.0, 2
            ) AS successful_value
        {FILTERED}
        GROUP BY t.payment_method
        ORDER BY attempts DESC
    """, tuple(filter_params))

    if not payment_data.empty:
        cols = st.columns(min(4, len(payment_data)))

        for i, method in enumerate(payment_data.head(4).itertuples()):
            cols[i].metric(
                method.payment_method,
                percentage(method.success_rate),
                f"{number(method.attempts)} attempts"
            )

    st.write("")

    left, right = st.columns(2)

    monthly = load_df(f"""
        SELECT
            substr(t.transaction_ts, 1, 7) AS month,
            t.status,
            COUNT(*) AS total
        {FILTERED}
        GROUP BY month, t.status
        ORDER BY month
    """, tuple(filter_params))

    with left:
        with st.container(border=True):
            section_header("Monthly transaction volume")

            if not monthly.empty:
                fig = px.bar(
                    monthly,
                    x="month",
                    y="total",
                    color="status",
                    barmode="stack",
                    color_discrete_map={
                        "success": GREEN,
                        "failed": RED,
                        "pending": YELLOW,
                        "refunded": PURPLE
                    }
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )
            else:
                empty_state()

    with right:
        with st.container(border=True):
            section_header("Payment method success rate")

            if not payment_data.empty:
                fig = px.bar(
                    payment_data,
                    x="payment_method",
                    y="success_rate",
                    color="success_rate",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )
            else:
                empty_state()

    with st.container(border=True):
        section_header("Payment method breakdown")

        st.dataframe(
            payment_data,
            use_container_width=True,
            hide_index=True
        )

    failures = load_df(f"""
        SELECT
            t.failure_reason,
            COUNT(*) AS occurrences
        {FILTERED}
        AND t.status = 'failed'
        AND t.failure_reason IS NOT NULL
        GROUP BY t.failure_reason
        ORDER BY occurrences DESC
    """, tuple(filter_params))

    with st.container(border=True):
        section_header("Failure reason analysis")

        if not failures.empty:
            fig = px.bar(
                failures,
                x="occurrences",
                y="failure_reason",
                orientation="h",
                color="occurrences",
                color_continuous_scale=["#49305F", PINK]
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            st.plotly_chart(
                chart_layout(fig, 300),
                use_container_width=True
            )
        else:
            empty_state(
                "No failed transactions with recorded failure reasons."
            )


# ============================================================
# 10. CUSTOMER INTELLIGENCE
# ============================================================

elif page == "Customer Intelligence":

    section_header(
        "Customer intelligence",
        "Understand customer value, acquisition and transaction behaviour."
    )

    customers = load_df("""
        SELECT
            c.customer_id,
            c.full_name,
            c.email,
            c.city,
            c.acquisition_channel,
            c.customer_status,
            COUNT(t.transaction_id) AS attempts,
            SUM(
                CASE WHEN t.status = 'success'
                THEN 1 ELSE 0 END
            ) AS successful_payments,
            ROUND(
                COALESCE(
                    SUM(
                        CASE WHEN t.status = 'success'
                        THEN t.amount_paise ELSE 0 END
                    ), 0
                ) / 100.0, 2
            ) AS value_inr
        FROM customers c
        LEFT JOIN transactions t
            ON c.customer_id = t.customer_id
        GROUP BY c.customer_id
    """)

    total = len(customers)
    active = (
        customers["customer_status"] == "active"
    ).sum()

    average_value = (
        customers["value_inr"].mean()
        if total else 0
    )

    a, b, c = st.columns(3)

    a.metric("CUSTOMER BASE", number(total))
    b.metric("ACTIVE CUSTOMERS", number(active))
    c.metric("AVERAGE CUSTOMER VALUE", money(average_value))

    st.write("")

    left, right = st.columns(2)

    acquisition = load_df("""
        SELECT
            acquisition_channel,
            COUNT(*) AS customers
        FROM customers
        GROUP BY acquisition_channel
        ORDER BY customers DESC
    """)

    city_data = load_df("""
        SELECT
            city,
            COUNT(*) AS customers
        FROM customers
        GROUP BY city
        ORDER BY customers DESC
        LIMIT 12
    """)

    with left:
        with st.container(border=True):
            section_header("Customer acquisition channels")

            if not acquisition.empty:
                fig = px.pie(
                    acquisition,
                    names="acquisition_channel",
                    values="customers",
                    hole=.60,
                    color_discrete_sequence=[
                        PURPLE, CYAN, BLUE, PINK, GREEN
                    ]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )
            else:
                empty_state()

    with right:
        with st.container(border=True):
            section_header("Customer distribution by city")

            if not city_data.empty:
                fig = px.bar(
                    city_data,
                    x="customers",
                    y="city",
                    orientation="h",
                    color="customers",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                fig.update_layout(
                    yaxis={"categoryorder": "total ascending"}
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )
            else:
                empty_state()

    with st.container(border=True):
        section_header("High-value customers")

        top = customers.sort_values(
            "value_inr",
            ascending=False
        ).head(20)

        st.dataframe(
            top[
                [
                    "full_name",
                    "city",
                    "acquisition_channel",
                    "attempts",
                    "successful_payments",
                    "value_inr"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    with st.container(border=True):
        section_header("Customer search")

        term = st.text_input(
            "Search customer name, email or city",
            placeholder="Enter search term..."
        )

        if term.strip():
            results = load_df("""
                SELECT
                    customer_id,
                    full_name,
                    email,
                    city,
                    acquisition_channel,
                    customer_status,
                    signup_date
                FROM customers
                WHERE full_name LIKE ?
                   OR email LIKE ?
                   OR city LIKE ?
                LIMIT 100
            """, (f"%{term.strip()}%",) * 3)

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# 11. MERCHANT ANALYTICS
# ============================================================

elif page == "Merchant Analytics":

    section_header(
        "Merchant analytics",
        "Compare merchant transaction volume and payment reliability."
    )

    merchant_data = load_df(f"""
        SELECT
            m.merchant_name,
            m.category,
            m.city,
            COUNT(t.transaction_id) AS attempts,
            SUM(t.status = 'success') AS successes,
            SUM(t.status = 'failed') AS failures,
            ROUND(
                100.0 * SUM(t.status = 'success') /
                NULLIF(COUNT(t.transaction_id), 0), 2
            ) AS success_rate,
            ROUND(
                COALESCE(
                    SUM(
                        CASE WHEN t.status = 'success'
                        THEN t.amount_paise ELSE 0 END
                    ), 0
                ) / 100.0, 2
            ) AS successful_value
        FROM transactions t
        JOIN customers c
            ON t.customer_id = c.customer_id
        JOIN merchants m
            ON t.merchant_id = m.merchant_id
        WHERE {WHERE}
        GROUP BY
            m.merchant_id,
            m.merchant_name,
            m.category,
            m.city
        ORDER BY successful_value DESC
    """, tuple(filter_params))

    a, b, c = st.columns(3)

    a.metric("MERCHANTS", number(len(merchant_data)))
    b.metric(
        "TRANSACTION ATTEMPTS",
        number(merchant_data["attempts"].sum())
    )
    c.metric(
        "SUCCESSFUL VALUE",
        money(merchant_data["successful_value"].sum())
    )

    st.write("")

    left, right = st.columns(2)

    with left:
        with st.container(border=True):
            section_header("Merchant transaction volume")

            if not merchant_data.empty:
                fig = px.bar(
                    merchant_data.head(12),
                    x="attempts",
                    y="merchant_name",
                    orientation="h",
                    color="attempts",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                fig.update_layout(
                    yaxis={"categoryorder": "total ascending"}
                )

                st.plotly_chart(
                    chart_layout(fig, 350),
                    use_container_width=True
                )
            else:
                empty_state()

    with right:
        with st.container(border=True):
            section_header("Merchant success rate")

            chart_data = merchant_data.dropna(
                subset=["success_rate"]
            ).sort_values(
                "success_rate",
                ascending=True
            ).tail(12)

            if not chart_data.empty:
                fig = px.bar(
                    chart_data,
                    x="success_rate",
                    y="merchant_name",
                    orientation="h",
                    color="success_rate",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                st.plotly_chart(
                    chart_layout(fig, 350),
                    use_container_width=True
                )
            else:
                empty_state()

    with st.container(border=True):
        section_header("Merchant performance table")

        st.dataframe(
            merchant_data,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 12. TRANSACTION EXPLORER
# ============================================================

elif page == "Transaction Explorer":

    section_header(
        "Transaction explorer",
        "Search, inspect and export individual payment records."
    )

    with st.container(border=True):
        search = st.text_input(
            "Search customer or merchant",
            placeholder="Enter a customer or merchant name..."
        )

        limit = st.selectbox(
            "Records to display",
            [50, 100, 250, 500, 1000],
            index=1
        )

    query = f"""
        SELECT
            t.transaction_id,
            c.full_name AS customer,
            c.city,
            m.merchant_name AS merchant,
            m.category,
            t.transaction_ts,
            ROUND(t.amount_paise / 100.0, 2) AS amount_inr,
            t.payment_method,
            t.status,
            t.failure_reason,
            t.device_type
        FROM transactions t
        JOIN customers c
            ON t.customer_id = c.customer_id
        JOIN merchants m
            ON t.merchant_id = m.merchant_id
        WHERE {WHERE}
    """

    params = list(filter_params)

    if search.strip():
        query += """
            AND (
                c.full_name LIKE ?
                OR m.merchant_name LIKE ?
            )
        """

        params.extend([
            f"%{search.strip()}%",
            f"%{search.strip()}%"
        ])

    query += """
        ORDER BY t.transaction_ts DESC
        LIMIT ?
    """

    params.append(limit)

    transactions = load_df(
        query,
        tuple(params)
    )

    a, b = st.columns(2)

    a.metric(
        "MATCHING TRANSACTIONS",
        number(len(transactions))
    )

    if not transactions.empty:
        b.metric(
            "DISPLAYED TRANSACTION VALUE",
            money(transactions["amount_inr"].sum())
        )

    with st.container(border=True):
        section_header("Transaction records")

        if not transactions.empty:
            st.dataframe(
                transactions,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "↓ Download transaction records",
                data=transactions.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="xenta_transactions.csv",
                mime="text/csv"
            )
        else:
            empty_state()


# ============================================================
# 13. ADVANCED ANALYTICS
# ============================================================

elif page == "Advanced Analytics":

    section_header(
        "Advanced analytics",
        "Explore customer cohorts, subscriptions and behavioural events."
    )

    tab1, tab2, tab3 = st.tabs([
        "Customer cohorts",
        "Subscriptions",
        "Customer events"
    ])

    with tab1:
        with st.container(border=True):
            section_header("Customer signup cohorts")

            cohorts = load_df("""
                SELECT
                    substr(signup_date, 1, 7) AS signup_month,
                    COUNT(*) AS customers
                FROM customers
                GROUP BY signup_month
                ORDER BY signup_month
            """)

            if not cohorts.empty:
                fig = px.bar(
                    cohorts,
                    x="signup_month",
                    y="customers",
                    color="customers",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

                st.dataframe(
                    cohorts,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                empty_state()

    with tab2:
        if "subscriptions" in TABLES:
            subscriptions = load_df("""
                SELECT
                    plan_name,
                    status,
                    COUNT(*) AS subscriptions,
                    ROUND(
                        SUM(monthly_price_paise) / 100.0, 2
                    ) AS monthly_value
                FROM subscriptions
                GROUP BY plan_name, status
                ORDER BY plan_name
            """)

            if not subscriptions.empty:
                fig = px.bar(
                    subscriptions,
                    x="plan_name",
                    y="subscriptions",
                    color="status",
                    barmode="group",
                    color_discrete_map={
                        "active": GREEN,
                        "cancelled": RED,
                        "expired": PURPLE
                    }
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

                st.dataframe(
                    subscriptions,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                empty_state("No subscription records found.")
        else:
            empty_state("Subscriptions table is unavailable.")

    with tab3:
        if "events" in TABLES:
            events = load_df("""
                SELECT
                    event_name,
                    COUNT(*) AS total_events
                FROM events
                GROUP BY event_name
                ORDER BY total_events DESC
            """)

            if not events.empty:
                fig = px.bar(
                    events,
                    x="total_events",
                    y="event_name",
                    orientation="h",
                    color="total_events",
                    color_continuous_scale=[
                        "#47317E", PURPLE, CYAN
                    ]
                )

                st.plotly_chart(
                    chart_layout(fig),
                    use_container_width=True
                )

                st.dataframe(
                    events,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                empty_state("No customer events found.")
        else:
            empty_state("Events table is unavailable.")


# ============================================================
# 14. REPORTS & EXPORTS
# ============================================================

elif page == "Reports & Exports":

    section_header(
        "Reports & exports",
        "Generate downloadable business intelligence reports."
    )

    report_type = st.selectbox(
        "Select report",
        [
            "Monthly payment performance",
            "Customer transaction summary",
            "Merchant performance",
            "Payment failure analysis"
        ]
    )

    if report_type == "Monthly payment performance":

        report = load_df("""
            SELECT *
            FROM v_monthly_payment_performance
            ORDER BY month
        """)

    elif report_type == "Customer transaction summary":

        report = load_df("""
            SELECT *
            FROM v_customer_transaction_summary
            ORDER BY gross_processed_paise DESC
        """)

    elif report_type == "Merchant performance":

        report = load_df("""
            SELECT
                m.merchant_name,
                m.category,
                COUNT(t.transaction_id) AS attempts,
                SUM(t.status = 'success') AS successes,
                SUM(t.status = 'failed') AS failures,
                ROUND(
                    100.0 * SUM(t.status = 'success') /
                    NULLIF(COUNT(t.transaction_id), 0), 2
                ) AS success_rate
            FROM merchants m
            LEFT JOIN transactions t
                ON m.merchant_id = t.merchant_id
            GROUP BY m.merchant_id
            ORDER BY attempts DESC
        """)

    else:

        report = load_df("""
            SELECT
                failure_reason,
                payment_method,
                device_type,
                COUNT(*) AS failures
            FROM transactions
            WHERE status = 'failed'
            GROUP BY
                failure_reason,
                payment_method,
                device_type
            ORDER BY failures DESC
        """)

    with st.container(border=True):
        section_header("Report preview")

        st.caption(f"{len(report):,} records generated")

        st.dataframe(
            report,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "↓ Download report as CSV",
            data=report.to_csv(
                index=False
            ).encode("utf-8"),
            file_name=(
                report_type.lower().replace(" ", "_") + ".csv"
            ),
            mime="text/csv",
            use_container_width=True
        )


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="
    display:flex;
    justify-content:space-between;
    flex-wrap:wrap;
    color:#7584A9;
    font-size:11px;
    padding:8px 0;
">
    <span>◈ XENTA PAYMENT INTELLIGENCE</span>
    <span>PYTHON · SQLITE · SQL · STREAMLIT · PLOTLY</span>
    <span>ALL DATA IS SYNTHETIC</span>
</div>
""", unsafe_allow_html=True)
