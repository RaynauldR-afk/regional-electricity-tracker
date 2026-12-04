from __future__ import annotations

from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {"date", "region", "consumption_kwh"}


def read_uploaded_data(uploaded_file) -> pd.DataFrame:
    """Read an uploaded CSV and validate the required column names."""
    frame = pd.read_csv(uploaded_file)
    missing = REQUIRED_COLUMNS - set(frame.columns.str.strip().str.lower())
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")
    frame.columns = frame.columns.str.strip().str.lower()
    return frame


def load_sample_data(path: str | Path) -> pd.DataFrame:
    """Load the project's included demonstration data."""
    return pd.read_csv(path)
