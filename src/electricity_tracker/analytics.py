from __future__ import annotations

import pandas as pd


def prepare_consumption_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize and validate consumption records."""
    data = frame.copy()
    data.columns = data.columns.str.strip().str.lower()
    required = {"date", "region", "consumption_kwh"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["region"] = data["region"].astype("string").str.strip()
    data["consumption_kwh"] = pd.to_numeric(data["consumption_kwh"], errors="coerce")
    data = data.dropna(subset=["date", "region", "consumption_kwh"])
    data = data[(data["region"] != "") & (data["consumption_kwh"] >= 0)]
    if data.empty:
        return data
    data["period"] = data["date"].dt.to_period("M").dt.to_timestamp()
    if "customer_count" in data.columns:
        data["customer_count"] = pd.to_numeric(data["customer_count"], errors="coerce")
    return data.sort_values("date").reset_index(drop=True)


def aggregate_by_region(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby("region", as_index=False)
        .agg(consumption_kwh=("consumption_kwh", "sum"), records=("consumption_kwh", "size"))
        .sort_values("consumption_kwh", ascending=False)
        .reset_index(drop=True)
    )


def aggregate_by_period(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby(["period", "region"], as_index=False)["consumption_kwh"]
        .sum()
        .sort_values(["period", "region"])
    )


def calculate_kpis(data: pd.DataFrame) -> dict[str, float | int]:
    total = float(data["consumption_kwh"].sum())
    return {
        "consumption": total,
        "cost": total * float(data.attrs.get("rate", 0.0)),
        "regions": int(data["region"].nunique()),
        "average": float(data["consumption_kwh"].mean()) if len(data) else 0.0,
    }
