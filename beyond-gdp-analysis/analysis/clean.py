"""
clean.py

Loads the 5 raw Eurostat CSVs (data/raw/*.csv) and returns each as a tidy
DataFrame with exactly these columns:

    country_code (str, upper, 2-letter)
    year         (int)
    <value_col>  (float, except population/employment handled in merge.py)

Each raw CSV is expected in the flattened Eurostat shape:

    geo,time,value

i.e. one row per (country, year) pair, which is what you get after
pulling from the Eurostat JSON-stat API and flattening the
dimension/value structure (see data/raw/_generate_mock_raw_data.py for a
worked illustration of that shape, and the project spec for the exact
API URLs Person 2 is pulling from).

Design notes:
- Loading is defensive: duplicate (geo, time) rows are rejected (fail
  loudly rather than silently picking one), rows with non-numeric or
  missing values are dropped with a warning, and country codes are
  upper-cased and stripped.
- Employment is NOT multiplied by 1000 here -- it stays in thousands
  (matching final_dataset.csv's employed_thousands column) and is
  converted to persons only inside metrics.py, right where it's used,
  so the "multiply by 1000" rule lives in exactly one place.
"""

from __future__ import annotations

import os

import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")

# filename -> (value column name in the cleaned frame, is the raw value an int?)
_FILES = {
    "gdp.csv": "gdp_meur",
    "household_consumption.csv": "hh_consumption_meur",
    "govt_consumption.csv": "govt_consumption_meur",
    "population.csv": "population",
    "employment.csv": "employed_thousands",
}


def _load_one(filename: str, value_col: str) -> pd.DataFrame:
    path = os.path.join(RAW_DIR, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Missing raw data file: {path}\n"
            f"Expected Eurostat pull for this dataset -- see PROJECT spec "
            f"for the exact API URL (owned by Person 2)."
        )

    df = pd.read_csv(path)

    expected_cols = {"geo", "time", "value"}
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"{filename}: missing expected column(s) {missing}. "
            f"Found columns: {list(df.columns)}"
        )

    df = df.rename(columns={"geo": "country_code", "time": "year", "value": value_col})

    df["country_code"] = df["country_code"].astype(str).str.strip().str.upper()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")

    before = len(df)
    df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
    df = df.dropna(subset=["country_code", "year", value_col])
    dropped = before - len(df)
    if dropped:
        print(f"[clean] {filename}: dropped {dropped} row(s) with missing/invalid data")

    df["year"] = df["year"].astype(int)

    dupes = df.duplicated(subset=["country_code", "year"], keep=False)
    if dupes.any():
        dupe_keys = df.loc[dupes, ["country_code", "year"]].drop_duplicates()
        raise ValueError(
            f"{filename}: duplicate (country_code, year) rows found, "
            f"refusing to silently pick one:\n{dupe_keys.to_string(index=False)}"
        )

    return df[["country_code", "year", value_col]].reset_index(drop=True)


def load_all() -> dict[str, pd.DataFrame]:
    """Returns {dataset_name: cleaned DataFrame} for all 5 raw datasets."""
    return {
        value_col: _load_one(filename, value_col)
        for filename, value_col in _FILES.items()
    }


def load_country_names() -> pd.DataFrame:
    """
    Optional country_code -> country_name lookup (data/raw/country_names.csv).
    Falls back to an empty mapping if that file doesn't exist; merge.py
    will leave country_name blank/NaN in that case rather than failing,
    since country_name isn't used in any derived metric.
    """
    path = os.path.join(RAW_DIR, "country_names.csv")
    if not os.path.exists(path):
        print("[clean] country_names.csv not found; country_name column will be empty")
        return pd.DataFrame(columns=["country_code", "country_name"])
    df = pd.read_csv(path)
    df["country_code"] = df["country_code"].astype(str).str.strip().str.upper()
    return df


if __name__ == "__main__":
    datasets = load_all()
    for name, df in datasets.items():
        print(f"\n{name}: {len(df)} rows, {df['country_code'].nunique()} countries, "
              f"years {df['year'].min()}-{df['year'].max()}")
        print(df.head(3).to_string(index=False))
