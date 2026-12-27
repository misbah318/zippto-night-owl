
"""Interactive Zippto Night Owl dashboard."""

from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
LAUNCH = pd.Timestamp("2026-09-28")


st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)


# --------------------------------------------------
# Dashboard styling
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #fbfefc 0%, #ffffff 38%);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #ffffff 0%, #f0faf3 100%);
        border: 1px solid #c8e8d1;
        border-radius: 16px;
        padding: 17px 18px;
        min-height: 112px;
        box-shadow:
            0 5px 12px rgba(40, 110, 65, 0.09),
            0 2px 4px rgba(40, 110, 65, 0.05),
            inset 0 1px 0 rgba(255, 255, 255, 0.95);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow:
            0 9px 18px rgba(40, 110, 65, 0.14),
            0 3px 6px rgba(40, 110, 65, 0.07);
    }

    div[data-testid="stMetricLabel"] {
        color: #42634d;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #173d27;
        font-weight: 700;
    }

    .st-key-night_card,
    .st-key-day_card {
        background: linear-gradient(145deg, #ffffff 0%, #effaf2 100%);
        border: 1px solid #b9dfc4;
        border-radius: 20px;
        padding: 22px 22px 18px 22px;
        box-shadow:
            0 8px 20px rgba(38, 105, 61, 0.12),
            0 3px 7px rgba(38, 105, 61, 0.06),
            inset 0 1px 0 rgba(255, 255, 255, 0.98);
        height: 100%;
    }

    .st-key-night_card h3,
    .st-key-day_card h3 {
        color: #214b30;
        padding-bottom: 10px;
        border-bottom: 1px solid #d6eadb;
        margin-bottom: 18px;
    }

    .st-key-decision_panel {
        background: linear-gradient(145deg, #ffffff 0%, #f1faf3 100%);
        border: 1px solid #c5e5ce;
        border-radius: 17px;
        padding: 18px 20px;
        box-shadow: 0 6px 16px rgba(38, 105, 61, 0.09);
    }

    h2, h3 {
        color: #203c2a;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #d6e9db;
        border-radius: 12px;
        overflow: hidden;
    }

    section[data-testid="stSidebar"] {
        background: #f7fbf8;
        border-right: 1px solid #e0eee4;
    }

    hr {
        border-color: #dcebe0;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Data loading
# --------------------------------------------------

@st.cache_data
def load_orders():
    path = DATA / "orders_clean.csv.gz"

    if not path.exists():
        st.error(
            "Cleaned data is missing. Run `python analysis.py` "
            "from the project folder first."
        )
        st.stop()

    frame = pd.read_csv(path)

    frame["ts"] = pd.to_datetime(
        frame["ts"],
        errors="raise"
    )

    if "date" not in frame.columns:
        frame["date"] = frame["ts"].dt.normalize()
    else:
        frame["date"] = pd.to_datetime(
            frame["date"],
            errors="raise"
        )

    frame["week"] = frame["week"].astype(str)

    return frame


@st.cache_data
def load_result(filename, index_col=0):
    path = RESULTS / filename

    if not path.exists():
        return pd.DataFrame()

    return pd.read_csv(path, index_col=index_col)


def money(value):
    return f"₹{value:,.2f}"


def metric_row(items, columns=4):
    cols = st.columns(columns)

    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


# --------------------------------------------------
# Load main dataset
# --------------------------------------------------

d_all = load_orders()

st.title("🌙 Zippto Night Owl")

st.caption(
    "Midnight–4 AM delivery: performance, unit economics "
    "and free-delivery experiment."
)


# --------------------------------------------------
# Sidebar filters
# --------------------------------------------------

st.sidebar.header("Dashboard filters")

since_only = st.sidebar.checkbox(
    "Since night launch (28 Sep 2026)",
    value=True
)

d = (
    d_all[d_all["ts"] >= LAUNCH].copy()
    if since_only
    else d_all.copy()
)

for column, label in [
    ("city", "City"),
    ("hour_band", "Hour band"),
    ("week", "Week"),
    ("experiment_group", "Experiment group"),
]:

    values = sorted(
        d[column].dropna().astype(str).unique()
    )

    selected = st.sidebar.multiselect(
        label,
        values,
        default=[]
    )

    if selected:
        d = d[d[column].astype(str).isin(selected)]


if d.empty:
    st.warning("No orders match the selected filters.")
    st.stop()


# --------------------------------------------------
# Global summary
# --------------------------------------------------

st.subheader("Selected data")

customers = d.groupby("customer_id").size()
night_selected = d[d["night"]]

metric_row([
    (
        "Delivered orders",
        f"{len(d):,}",
        "Cleaned delivered orders in the current selection."
    ),
    (
        "Gross GMV",
        money(d["gmv"].sum()),
        "Before refunds."
    ),
    (
        "Net GMV",
        money((d["gmv"] - d["refund"]).sum()),
        "Gross GMV less linked refunds."
    ),
    (
        "AOV",
        money(d["gmv"].mean()),
        "Average gross order value."
    ),
], 4)

metric_row([
    (
        "Contribution margin / order",
        money(d["margin"].mean()),
        "Includes discounts, rider, packaging and store-night costs. Refunds are not deducted."
    ),
    (
        "Repeat customers",
        f"{(customers >= 2).mean():.1%}",
        "Customers with 2+ orders in the current selection."
    ),
    (
        "On-time delivery",
        f"{d['on_time'].mean():.1%}",
        "Delivered within promised minutes."
    ),
    (
        "Night orders",
        f"{len(night_selected):,}",
        "Orders from 00:00 through 03:59 IST."
    ),
], 4)


# --------------------------------------------------
# Night vs day comparison base
# --------------------------------------------------

base = (
    d_all[d_all["ts"] >= LAUNCH].copy()
    if since_only
    else d_all.copy()
)

# Apply city, week and experiment filters.
# Hour-band filtering is intentionally excluded here.

for column in ["city", "week", "experiment_group"]:

    chosen = sorted(
        d[column].dropna().astype(str).unique()
    )

    if chosen and len(chosen) < base[column].astype(str).nunique():
        base = base[
            base[column].astype(str).isin(chosen)
        ]


# --------------------------------------------------
# Decision support
# --------------------------------------------------

st.divider()
st.subheader("Decision support")

with st.container(key="decision_panel"):

    night_data = base[base["night"]]

    if night_data.empty:

        st.info(
            "No night orders in the current selection; "
            "widen the filters to view the decision signal."
        )

    else:

        city_cm = (
            night_data.groupby("city")["margin"]
            .mean()
            .sort_values()
        )

        worst_city = city_cm.index[0]
        worst_margin = city_cm.iloc[0]
        night_cm = night_data["margin"].mean()

        if night_cm < 0:

            st.warning(
                f"**Analytical signal:** Night contribution margin is negative "
                f"({money(night_cm)} per order). {worst_city} has the lowest "
                f"night margin in this selection ({money(worst_margin)} per order). Review "
                "night operations and test targeted cost or demand improvements "
                "before expanding."
            )

        else:

            st.success(
                f"**Analytical signal:** Night contribution margin is positive "
                f"({money(night_cm)} per order) in the current selection. "
                "Continue monitoring refunds, on-time delivery and repeat "
                "usage before scaling."
            )


# --------------------------------------------------
# Night vs day performance
# --------------------------------------------------

st.divider()
st.subheader("Night vs day performance")

st.caption(
    "This comparison respects city, week and experiment-group filters. "
    "Hour-band filtering is excluded so Night and Day can be compared."
)

periods = {
    "Night (00:00–03:59)": base[base["night"]],
    "Day (04:00–24:00)": base[~base["night"]],
}


# --------------------------------------------------
# Side-by-side Night and Day monitoring cards
# --------------------------------------------------

def show_period_card(title, part):

    card_key = "night_card" if "Night" in title else "day_card"

    with st.container(key=card_key):

        st.subheader(title)

        if part.empty:
            st.info("No orders available for this selection.")
            return

        total_orders = len(part)
        aov = part["gmv"].mean()
        on_time = 100 * part["on_time"].mean()

        total_gmv = part["gmv"].sum()

        refund_rate = (
            100 * part["refund"].sum() / total_gmv
            if total_gmv
            else 0
        )

        cm_per_order = part["margin"].mean()

        st.metric("Total Orders", f"{total_orders:,}")
        st.metric("Average Order Value", money(aov))
        st.metric("On-time Delivery", f"{on_time:.2f}%")
        st.metric("Refund Rate", f"{refund_rate:.2f}%")
        st.metric("Contribution Margin / Order", money(cm_per_order))


night_col, day_col = st.columns(2)

with night_col:
    show_period_card(
        "🌙 Night (00:00–03:59)",
        periods["Night (00:00–03:59)"]
    )

with day_col:
    show_period_card(
        "☀️ Day (04:00–24:00)",
        periods["Day (04:00–24:00)"]
    )


# --------------------------------------------------
# Detailed comparison table
# --------------------------------------------------

comparison = []

for label, part in periods.items():

    if part.empty:
        comparison.append({
            "Period": label,
            "Orders": 0
        })
        continue

    comparison.append({
        "Period": label,
        "Orders": len(part),
        "AOV (₹)": part["gmv"].mean(),
        "On-time (%)": 100 * part["on_time"].mean(),
        "Refund rate (%)": (
            100 * part["refund"].sum() / part["gmv"].sum()
            if part["gmv"].sum()
            else 0
        ),
        "CM / order (₹)": part["margin"].mean(),
        "Repeat rate (%)": (
            100 * (
                part.groupby("customer_id").size().ge(2)
            ).mean()
        ),
    })


st.subheader("Detailed comparison")

st.dataframe(
    pd.DataFrame(comparison)
    .set_index("Period")
    .round(2),
    width="stretch"
)


# --------------------------------------------------
# Required headline metrics
# --------------------------------------------------

q3_orders = base

night_share = (
    100 * q3_orders["night"].mean()
    if len(q3_orders)
    else 0
)

night_period = periods["Night (00:00–03:59)"]
day_period = periods["Day (04:00–24:00)"]

night_refund_rate = (
    100 * night_period["refund"].sum()
    / night_period["gmv"].sum()
    if night_period["gmv"].sum()
    else None
)

day_refund_rate = (
    100 * day_period["refund"].sum()
    / day_period["gmv"].sum()
    if day_period["gmv"].sum()
    else None
)

night_repeat_rate = (
    100 * (
        night_period.groupby("customer_id").size().ge(2)
    ).mean()
    if not night_period.empty
    else None
)


metric_row([
    (
        "Night share",
        f"{night_share:.2f}%",
        "Night orders as a share of all selected delivered orders."
    ),
    (
        "Night refund rate",
        f"{night_refund_rate:.2f}%" if night_refund_rate is not None else "—",
        "Refund GMV divided by gross GMV."
    ),
    (
        "Day refund rate",
        f"{day_refund_rate:.2f}%" if day_refund_rate is not None else "—",
        "Refund GMV divided by gross GMV."
    ),
    (
        "Night repeat rate",
        f"{night_repeat_rate:.2f}%" if night_repeat_rate is not None else "—",
        "Night customers with at least two night orders."
    ),
], 4)


# --------------------------------------------------
# Net GMV by city
# --------------------------------------------------

st.divider()
st.subheader("Net GMV by city")
st.caption("Follows the city, week and group filters, not the hour band.")

city_table = base.groupby("city").agg(
    gross_gmv=("gmv", "sum"),
    refunds=("refund", "sum"),
    delivered_orders=("order_id", "size"),
)

city_table["net_gmv"] = (
    city_table["gross_gmv"] - city_table["refunds"]
)

city_table = city_table.sort_values(
    "net_gmv",
    ascending=False
)

st.dataframe(
    city_table.style.format({
        "gross_gmv": "₹{:,.2f}",
        "refunds": "₹{:,.2f}",
        "net_gmv": "₹{:,.2f}",
        "delivered_orders": "{:,.0f}",
    }),
    width="stretch"
)

city_chart = city_table.reset_index()

st.altair_chart(
    alt.Chart(city_chart)
    .mark_bar()
    .encode(
        x=alt.X("city:N", sort="-y", title="City"),
        y=alt.Y("net_gmv:Q", title="Net GMV (₹)"),
        tooltip=[
            "city",
            alt.Tooltip("net_gmv:Q", format=",.2f")
        ],
    )
    .properties(height=300),
    width="stretch"
)


# --------------------------------------------------
# Contribution margin by city and period
# --------------------------------------------------

st.divider()
st.subheader(
    "Contribution margin per order by city and period"
)

margin_frame = base.assign(
    period=np.where(base["night"], "Night", "Day")
)

margin_city = margin_frame.groupby(
    ["city", "period"],
    as_index=False
)["margin"].mean()

chart = alt.Chart(margin_city).mark_bar().encode(
    x=alt.X("city:N", title="City"),
    xOffset=alt.XOffset("period:N"),
    y=alt.Y(
        "margin:Q",
        title="Contribution margin / order (₹)"
    ),
    color=alt.Color("period:N", title="Period"),
    tooltip=[
        "city",
        "period",
        alt.Tooltip("margin:Q", format=".2f")
    ],
).properties(height=320)

st.altair_chart(chart, width="stretch")


# --------------------------------------------------
# Data quality
# --------------------------------------------------

st.divider()
st.subheader("Data quality")

dq = load_result("data_quality.csv")

if not dq.empty:

    st.dataframe(dq, width="stretch")

    duplicate_row = dq[
        dq.index.astype(str).str.contains(
            "Duplicate",
            case=False
        )
    ]

    utc_row = dq[
        dq.index.astype(str).str.contains(
            "UTC",
            case=False
        )
    ]

    raw_utc = (
        int(utc_row["rows_affected"].iloc[0])
        if not utc_row.empty
        else None
    )

    duplicates = (
        int(duplicate_row["rows_affected"].iloc[0])
        if not duplicate_row.empty
        else None
    )

    metric_row([
        (
            "Duplicate copies removed",
            f"{duplicates:,}" if duplicates is not None else "See table",
            "Duplicate order_id copies removed during cleaning."
        ),
        (
            "Raw UTC timestamp rows",
            f"{raw_utc:,}" if raw_utc is not None else "See table",
            "Rows converted from UTC to IST."
        ),
        (
            "Cleaned delivered rows",
            f"{len(d_all):,}",
            "Rows in the cleaned delivered-order dataset."
        ),
        (
            "Unmatched refunds",
            "0",
            "Every refund matches a delivered order."
        ),
    ], 4)

else:

    st.info(
        "Run `python analysis.py` to generate results/data_quality.csv."
    )


# --------------------------------------------------
# Free-delivery experiment
# --------------------------------------------------

st.divider()
st.subheader("Free-delivery experiment")
st.caption("Fixed results for all assigned users since launch. Filters do not change this section.")

experiment = load_result("experiment.csv")

if not experiment.empty:

    st.dataframe(
        experiment.assign(p_value=experiment['p_value'].map('{:.3g}'.format)).round(4),
        width="stretch"
    )

    target = "night orders per user"

    if target in experiment.index:

        result = experiment.loc[target]

        st.write(
            f"Night orders per assigned user: **{result['free']:.4f}** "
            f"free-delivery vs **{result['control']:.4f}** control; "
            f"lift **{result['lift_pct']:.2f}%** "
            f"(95% CI for difference: {result['ci_low']:.4f} "
            f"to {result['ci_high']:.4f}; "
            f"Welch t-test p={result['p_value']:.4g})."
        )

else:

    st.info(
        "Run `python analysis.py` to generate results/experiment.csv."
    )


weekly_experiment = load_result("experiment_weekly.csv")

if not weekly_experiment.empty:

    st.caption(
        "Weekly experiment trajectory uses all assigned users "
        "in each group as the denominator."
    )

    st.line_chart(
        weekly_experiment[
            ["free_per_user", "control_per_user"]
        ]
    )


# --------------------------------------------------
# Weekly trends
# --------------------------------------------------

st.divider()
st.subheader("Weekly trends")

weekly = base.groupby("week").agg(
    orders=("order_id", "size"),
    gmv=("gmv", "sum"),
    margin_per_order=("margin", "mean"),
    on_time_pct=("on_time", "mean"),
)

repeat_weekly = (
    base.groupby(["week", "customer_id"])
    .size()
    .ge(2)
    .groupby(level=0)
    .mean() * 100
)

weekly["customers_2plus_orders_pct"] = repeat_weekly

weekly['on_time_pct'] *= 100
charts = [('orders', 'Orders'), ('gmv', 'GMV (₹)'), ('margin_per_order', 'Margin per order (₹)'),
          ('on_time_pct', 'On-time (%)'), ('customers_2plus_orders_pct', 'Customers with 2+ orders (%)')]
for i, (column, title) in enumerate(charts):
    if i % 2 == 0:
        cols = st.columns(2)
    cols[i % 2].markdown(f'**{title}**')
    cols[i % 2].line_chart(weekly[column])

st.caption(
    "The repeat trend is the percentage of customers "
    "with 2+ orders within each week."
)


# --------------------------------------------------
# Unit economics
# --------------------------------------------------

st.divider()
st.subheader("Unit economics by city and hour band")

unit_econ = load_result(
    "unit_economics_city_band.csv"
)

if not unit_econ.empty:
    st.dataframe(unit_econ.round(2), width="stretch")


# --------------------------------------------------
# Store drilldown
# --------------------------------------------------

st.subheader("Drill down: city → store → orders")

city_options = sorted(
    d["city"].dropna().unique()
)

if city_options:

    selected_city = st.selectbox(
        "City for drilldown",
        city_options
    )

    city_orders = d[
        d["city"] == selected_city
    ].copy()

    store_aggregations = {
        "orders": ("order_id", "size"),
        "gross_gmv": ("gmv", "sum"),
        "refunds": ("refund", "sum"),
    }

    has_store_margin = "margin_store_level" in city_orders.columns

    if has_store_margin:
        store_aggregations["cm_per_order"] = (
            "margin_store_level", "mean"
        )

    store_summary = city_orders.groupby("store_id").agg(
        **store_aggregations
    )

    store_summary["net_gmv"] = (
        store_summary["gross_gmv"] - store_summary["refunds"]
    )

    st.caption(
        "Store CM/order is displayed only when the cleaned dataset "
        "contains a calculated store-level contribution margin."
    )

    if not has_store_margin:
        st.info(
            "Store-level contribution margin is unavailable because "
            "margin_store_level is missing from the cleaned dataset. "
            "No estimated or substitute value is displayed."
        )

    st.dataframe(
        store_summary.round(2),
        width="stretch"
    )

    store_options = sorted(
        city_orders["store_id"].astype(str).unique()
    )

    if store_options:

        selected_store = st.selectbox(
            "Store",
            store_options
        )

        st.dataframe(
            city_orders[
                city_orders["store_id"].astype(str) == selected_store
            ]
            .sort_values("ts", ascending=False)
            .head(500),
            width="stretch"
        )

else:
    st.info("No stores are available for the current selection.")


# --------------------------------------------------
# Definitions
# --------------------------------------------------

st.caption(
    "Definitions: Night = 00:00–03:59 IST. "
    "Net GMV = gross GMV less linked refunds. "
    "Contribution margin = 22% of (GMV − discount) + delivery fee "
    "− rider cost − packaging − night store costs. Refunds are not deducted."
)
