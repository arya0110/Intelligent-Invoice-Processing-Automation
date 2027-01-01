
import json
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_DIR / "database" / "invoices.db"

st.set_page_config(
    page_title="Invoice Automation | Control Center",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background: rgba(128,128,128,0.07);
        border: 1px solid rgba(128,128,128,0.18);
        padding: 18px;
        border-radius: 12px;
    }

    .main-title {
        font-size: 30px;
        font-weight: 750;
        letter-spacing: -0.8px;
    }

    .subtitle {
        color: #888888;
        font-size: 14px;
    }

    .section-heading {
        font-size: 20px;
        font-weight: 650;
    }

    .status-note {
        padding: 12px;
        border-radius: 8px;
        background: rgba(128,128,128,0.08);
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

@st.cache_data(ttl=5)
def load_data():

    if not DB_PATH.exists():
        return pd.DataFrame(), pd.DataFrame()

    connection = sqlite3.connect(DB_PATH)

    try:
        invoices = pd.read_sql_query(
            """
            SELECT
                file_name,
                supplier,
                invoice_number,
                invoice_date,
                net_amount,
                vat_rate,
                vat_amount,
                total_amount,
                extraction_status,
                validation_status,
                validation_issues,
                created_at,
                updated_at
            FROM invoices
            ORDER BY updated_at DESC
            """,
            connection
        )

        logs = pd.read_sql_query(
            """
            SELECT
                id,
                file_name,
                event_type,
                event_details,
                event_time
            FROM processing_logs
            ORDER BY id DESC
            LIMIT 200
            """,
            connection
        )

        return invoices, logs

    finally:
        connection.close()


invoices, logs = load_data()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown(
        '<div class="main-title">'
        'INVOICE AUTOMATION'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Intelligent Business Process Automation | Control Center'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.divider()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("CONTROL PANEL")
st.sidebar.caption("Invoice Processing System")

st.sidebar.markdown("---")

if not invoices.empty:

    statuses = sorted(
        invoices["validation_status"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_statuses = st.sidebar.multiselect(
        "Filter by status",
        options=statuses,
        default=statuses
    )

    suppliers = sorted(
        invoices["supplier"]
        .dropna()
        .unique()
        .tolist()
    )

    selected_suppliers = st.sidebar.multiselect(
        "Filter by supplier",
        options=suppliers,
        default=suppliers
    )

else:
    selected_statuses = []
    selected_suppliers = []

st.sidebar.markdown("---")

st.sidebar.caption("DATABASE")
st.sidebar.code("database/invoices.db")

st.sidebar.caption("PROCESSING ENGINE")
st.sidebar.success("SQLite connection configured")


# --------------------------------------------------
# EMPTY DATABASE CHECK
# --------------------------------------------------

if invoices.empty:

    st.warning(
        "No invoice records found. "
        "Run the invoice processing system first."
    )

    st.stop()


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered = invoices[
    invoices["validation_status"].isin(selected_statuses)
    & invoices["supplier"].isin(selected_suppliers)
].copy()


# --------------------------------------------------
# OVERVIEW METRICS
# --------------------------------------------------

total = len(invoices)

approved = (
    invoices["validation_status"] == "APPROVED"
).sum()

duplicates = (
    invoices["validation_status"] == "DUPLICATE"
).sum()

manual_review = (
    invoices["validation_status"] == "MANUAL_REVIEW"
).sum()

invoice_value = pd.to_numeric(
    invoices["total_amount"],
    errors="coerce"
).fillna(0).sum()

st.subheader("System Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Invoices", f"{total:,}")
c2.metric("Approved", f"{approved:,}")
c3.metric("Duplicates", f"{duplicates:,}")
c4.metric("Manual Review", f"{manual_review:,}")
c5.metric("Invoice Value", f"€{invoice_value:,.2f}")

st.caption(
    "Invoice value represents the sum of all stored invoice totals, "
    "including duplicate submissions. It is not a payable balance."
)

st.divider()


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

st.subheader("Processing Analytics")

left, right = st.columns(2)

with left:

    st.markdown("**Invoice Status Distribution**")

    status_counts = (
        invoices["validation_status"]
        .value_counts()
        .rename_axis("Status")
        .reset_index(name="Invoices")
    )

    st.bar_chart(
        status_counts,
        x="Status",
        y="Invoices",
        color="#3478C8"
    )

with right:

    st.markdown("**Supplier Invoice Value**")

    supplier_values = invoices.copy()

    supplier_values["total_amount"] = pd.to_numeric(
        supplier_values["total_amount"],
        errors="coerce"
    ).fillna(0)

    supplier_chart = (
        supplier_values.groupby("supplier")["total_amount"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
        .reset_index()
    )

    supplier_chart.columns = ["Supplier", "Invoice Value (€)"]

    st.bar_chart(
        supplier_chart,
        x="Supplier",
        y="Invoice Value (€)"
    )


st.divider()


# --------------------------------------------------
# INVOICE REGISTER
# --------------------------------------------------

st.subheader("Invoice Register")

search = st.text_input(
    "Search by invoice number, supplier or filename",
    placeholder="Search invoices..."
)

if search:

    mask = (
        filtered["file_name"].fillna("").str.contains(
            search, case=False
        )
        | filtered["supplier"].fillna("").str.contains(
            search, case=False
        )
        | filtered["invoice_number"].fillna("").str.contains(
            search, case=False
        )
    )

    filtered = filtered[mask]


display_columns = [
    "file_name",
    "supplier",
    "invoice_number",
    "net_amount",
    "vat_amount",
    "total_amount",
    "validation_status"
]

st.dataframe(
    filtered[display_columns],
    use_container_width=True,
    hide_index=True,
    column_config={
        "file_name": "File",
        "supplier": "Supplier",
        "invoice_number": "Invoice Number",
        "net_amount": st.column_config.NumberColumn(
            "Net (€)", format="€%.2f"
        ),
        "vat_amount": st.column_config.NumberColumn(
            "VAT (€)", format="€%.2f"
        ),
        "total_amount": st.column_config.NumberColumn(
            "Total (€)", format="€%.2f"
        ),
        "validation_status": "Validation Status"
    }
)

csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Invoice Register (CSV)",
    data=csv_data,
    file_name="invoice_register.csv",
    mime="text/csv"
)


st.divider()


# --------------------------------------------------
# EXCEPTION MANAGEMENT
# --------------------------------------------------

st.subheader("Exception Management")

exceptions = invoices[
    invoices["validation_status"].isin(
        ["DUPLICATE", "MANUAL_REVIEW"]
    )
].copy()


def format_issues(value):

    try:
        issues = json.loads(value)
        return ", ".join(issues) if issues else "No issues"
    except (ValueError, TypeError):
        return "Unable to read issues"


if exceptions.empty:

    st.success("No invoice exceptions detected.")

else:

    exceptions["Detected Issues"] = (
        exceptions["validation_issues"].apply(format_issues)
    )

    st.dataframe(
        exceptions[
            [
                "file_name",
                "supplier",
                "invoice_number",
                "validation_status",
                "Detected Issues"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


st.divider()


# --------------------------------------------------
# AUDIT LOG
# --------------------------------------------------

st.subheader("Processing Audit Trail")

if logs.empty:

    st.info("No processing logs available.")

else:

    st.dataframe(
        logs,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Intelligent Invoice Processing & Approval Automation | "
    "Local Demonstration Environment | Synthetic Test Data"
)
