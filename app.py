from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from src.electricity_tracker.analytics import (
    aggregate_by_region,
    aggregate_by_period,
    calculate_kpis,
    prepare_consumption_data,
)
from src.electricity_tracker.data import load_sample_data, read_uploaded_data

load_dotenv()
ROOT = Path(__file__).parent
DEFAULT_RATE = float(os.getenv("DEFAULT_RATE_KES_PER_KWH", "25.00"))
CURRENCY = os.getenv("CURRENCY", "KES")

st.set_page_config(
    page_title="Regional Electricity Consumption Tracker",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Regional Electricity Consumption Tracker")
st.caption(
    "Monitor electricity usage by region, estimate bills, compare performance, "
    "and export analysis. Costs are estimates based on the tariff you select."
)

with st.sidebar:
    st.header("Analysis settings")
    rate = st.number_input(
        f"Estimated electricity price ({CURRENCY}/kWh)",
        min_value=0.01,
        value=max(DEFAULT_RATE, 0.01),
        step=0.50,
        help="Illustrative rate only. Replace with your applicable tariff before using this for billing.",
    )
    st.markdown("---")
    st.subheader("Data source")
    uploaded = st.file_uploader(
        "Upload a CSV file",
        type=["csv"],
        help="Required columns: date, region, consumption_kwh. Optional: customer_count.",
    )
    st.caption("No file? The dashboard loads the included demonstration dataset.")

try:
    raw = read_uploaded_data(uploaded) if uploaded is not None else load_sample_data(ROOT / "data" / "sample_consumption.csv")
    data = prepare_consumption_data(raw)
except Exception as exc:
    st.error(f"Could not load the data: {exc}")
    st.info("Check that your CSV has date, region and consumption_kwh columns.")
    st.stop()

if data.empty:
    st.warning("There are no valid consumption records to analyse.")
    st.stop()

data["estimated_cost"] = data["consumption_kwh"] * rate

min_date = data["date"].min().date()
max_date = data["date"].max().date()
with st.sidebar:
    date_range = st.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    regions = sorted(data["region"].unique().tolist())
    selected_regions = st.multiselect("Regions", regions, default=regions)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = data[
    data["date"].dt.date.between(start_date, end_date)
    & data["region"].isin(selected_regions)
].copy()

if filtered.empty:
    st.warning("No records match the selected date range and regions.")
    st.stop()

kpis = calculate_kpis(filtered)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total consumption", f"{kpis['consumption']:,.0f} kWh")
c2.metric("Estimated total cost", f"{CURRENCY} {kpis['cost']:,.2f}")
c3.metric("Regions analysed", f"{kpis['regions']:,}")
c4.metric("Average per record", f"{kpis['average']:,.1f} kWh")

st.markdown("### Regional cost and consumption")
regional = aggregate_by_region(filtered)
regional["estimated_cost"] = regional["consumption_kwh"] * rate
left, right = st.columns(2)
with left:
    fig = px.bar(
        regional.sort_values("consumption_kwh", ascending=False),
        x="region", y="consumption_kwh", color="region",
        title="Electricity consumption by region",
        labels={"region": "Region", "consumption_kwh": "Consumption (kWh)"},
    )
    fig.update_layout(showlegend=False, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)
with right:
    fig = px.bar(
        regional.sort_values("estimated_cost", ascending=False),
        x="region", y="estimated_cost", color="region",
        title="Estimated electricity cost by region",
        labels={"region": "Region", "estimated_cost": f"Estimated cost ({CURRENCY})"},
    )
    fig.update_layout(showlegend=False, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("### Consumption trend")
period = aggregate_by_period(filtered)
trend = px.line(
    period, x="period", y="consumption_kwh", color="region", markers=True,
    title="Consumption over time",
    labels={"period": "Month", "consumption_kwh": "Consumption (kWh)", "region": "Region"},
)
st.plotly_chart(trend, use_container_width=True)

st.markdown("### Regional breakdown")
display = regional.rename(columns={
    "region": "Region",
    "consumption_kwh": "Consumption (kWh)",
    "records": "Records",
})
display["Estimated cost"] = display["Consumption (kWh)"] * rate
display["Share of consumption (%)"] = (
    display["Consumption (kWh)"] / display["Consumption (kWh)"].sum() * 100
).round(2)
display = display.rename(columns={"Consumption (kWh)": "Consumption (kWh)"})
st.dataframe(
    display[["Region", "Consumption (kWh)", "Records", "Share of consumption (%)", "Estimated cost"]]
    .style.format({
        "Consumption (kWh)": "{:,.2f}",
        "Share of consumption (%)": "{:.2f}%",
        "Estimated cost": f"{CURRENCY} {{:,.2f}}",
    }),
    use_container_width=True,
    hide_index=True,
)

st.markdown("### Highest-consuming regions")
top = regional.nlargest(min(5, len(regional)), "consumption_kwh")
if not top.empty:
    pie = px.pie(top, names="region", values="consumption_kwh", hole=0.45,
                 title="Consumption share — top five regions")
    st.plotly_chart(pie, use_container_width=True)

st.markdown("### Data preview")
st.dataframe(filtered.sort_values("date", ascending=False), use_container_width=True, hide_index=True)

csv = display.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download regional summary (CSV)",
    data=csv,
    file_name="regional_electricity_summary.csv",
    mime="text/csv",
)

st.caption(
    f"Estimated cost = consumption (kWh) × {CURRENCY} {rate:,.2f}/kWh. "
    "This is an analytical estimate, not an official utility invoice. "
    "It excludes taxes, levies, fixed charges, demand charges, and tariff bands unless included in your rate."
)
