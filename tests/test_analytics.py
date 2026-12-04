import pandas as pd

from src.electricity_tracker.analytics import (
    aggregate_by_region,
    aggregate_by_period,
    prepare_consumption_data,
)


def sample():
    return pd.DataFrame({
        "date": ["2026-01-01", "2026-01-15", "2026-02-01", "bad-date"],
        "region": ["North", "North", "South", "West"],
        "consumption_kwh": [10, 20, 40, 99],
    })


def test_prepare_drops_invalid_dates_and_creates_period():
    result = prepare_consumption_data(sample())
    assert len(result) == 3
    assert "period" in result.columns


def test_region_aggregation():
    result = aggregate_by_region(prepare_consumption_data(sample()))
    north = result.loc[result["region"] == "North", "consumption_kwh"].iloc[0]
    assert north == 30


def test_period_aggregation():
    result = aggregate_by_period(prepare_consumption_data(sample()))
    assert len(result) == 2
