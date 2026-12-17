# =============================================================================
# data/fetch_data.py — PERSON 2
# Downloads all 5 raw datasets from Eurostat for all EU countries.
# Run from project root: python data/fetch_data.py
# =============================================================================

import sys
import os
import requests
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    EUROSTAT_BASE,
    DATASET_GDP, DATASET_HH, DATASET_POPULATION, DATASET_EMPLOYMENT,
    NA_GDP, NA_HH_CONSUMPTION, NA_GOVT_CONSUMPTION,
    UNIT_CURRENT_MEUR, UNIT_POPULATION, UNIT_EMPLOYMENT,
    RAW_DIR,
    RAW_GDP_FILE, RAW_HH_FILE, RAW_GOVT_FILE, RAW_POP_FILE, RAW_EMP_FILE,
)

os.makedirs(RAW_DIR, exist_ok=True)


def fetch_eurostat(dataset, params):
    """Call Eurostat JSON API and return a tidy (geo, time, value) DataFrame."""
    params = {**params, "format": "JSON", "lang": "EN"}
    url = f"{EUROSTAT_BASE}/{dataset}"

    print(f"  Fetching {dataset} ...")
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    dims   = data["dimension"]
    values = data["value"]

    # Build ordered dimension sizes
    dim_order = data["id"]          # e.g. ["freq","unit","na_item","geo","time"]
    dim_sizes = [len(dims[d]["category"]["index"]) for d in dim_order]
    dim_labels = [
        {v: k for k, v in dims[d]["category"]["index"].items()}
        for d in dim_order
    ]

    rows = []
    for flat_idx, val in values.items():
        flat_idx = int(flat_idx)
        # Convert flat index to per-dimension indices
        indices = []
        remainder = flat_idx
        for size in reversed(dim_sizes):
            indices.append(remainder % size)
            remainder //= size
        indices.reverse()

        row = {dim_order[i]: dim_labels[i][indices[i]] for i in range(len(dim_order))}
        row["value"] = val
        rows.append(row)

    return pd.DataFrame(rows)


def save_gdp():
    """GDP at market prices — nama_10_gdp, B1GQ, CP_MEUR."""
    df = fetch_eurostat(DATASET_GDP, {
        "na_item": NA_GDP,
        "unit":    UNIT_CURRENT_MEUR,
        "freq":    "A",
    })
    df = df[["geo", "time", "value"]].rename(columns={
        "geo":   "country_code",
        "time":  "year",
        "value": "gdp_meur",
    })
    df["year"] = df["year"].astype(int)
    df.to_csv(RAW_GDP_FILE, index=False)
    print(f"  Saved {RAW_GDP_FILE}  ({len(df)} rows, {df['country_code'].nunique()} countries)")


def save_household_consumption():
    """Household final consumption — nama_10_fcs, P31_S14, CP_MEUR."""
    df = fetch_eurostat(DATASET_HH, {
        "na_item": NA_HH_CONSUMPTION,
        "unit":    UNIT_CURRENT_MEUR,
        "freq":    "A",
    })
    df = df[["geo", "time", "value"]].rename(columns={
        "geo":   "country_code",
        "time":  "year",
        "value": "hh_consumption_meur",
    })
    df["year"] = df["year"].astype(int)
    df.to_csv(RAW_HH_FILE, index=False)
    print(f"  Saved {RAW_HH_FILE}  ({len(df)} rows)")


def save_govt_consumption():
    """Government final consumption — nama_10_gdp, P3_S13, CP_MEUR."""
    df = fetch_eurostat(DATASET_GDP, {
        "na_item": NA_GOVT_CONSUMPTION,
        "unit":    UNIT_CURRENT_MEUR,
        "freq":    "A",
    })
    df = df[["geo", "time", "value"]].rename(columns={
        "geo":   "country_code",
        "time":  "year",
        "value": "govt_consumption_meur",
    })
    df["year"] = df["year"].astype(int)
    df.to_csv(RAW_GOVT_FILE, index=False)
    print(f"  Saved {RAW_GOVT_FILE}  ({len(df)} rows)")


def save_population():
    """Population on 1 January — demo_pjan, TOTAL, NR."""
    df = fetch_eurostat(DATASET_POPULATION, {
        "age":  "TOTAL",
        "sex":  "T",
        "unit": UNIT_POPULATION,
        "freq": "A",
    })
    df = df[["geo", "time", "value"]].rename(columns={
        "geo":   "country_code",
        "time":  "year",
        "value": "population",
    })
    df["year"]       = df["year"].astype(int)
    df["population"] = df["population"].astype(int)
    df.to_csv(RAW_POP_FILE, index=False)
    print(f"  Saved {RAW_POP_FILE}  ({len(df)} rows)")


def save_employment():
    """Employment (LFS) — lfsi_emp_a, EMP_LFS, THS_PER, age 15-64."""
    df = fetch_eurostat(DATASET_EMPLOYMENT, {
        "indic_em": "EMP_LFS",
        "sex":      "T",
        "unit":     UNIT_EMPLOYMENT,
        "freq":     "A",
    })
    # Keep only the total age bracket (Y15-64) if present, otherwise Y20-64
    if "age" in df.columns:
        if "Y15-64" in df["age"].values:
            df = df[df["age"] == "Y15-64"]
        elif "Y20-64" in df["age"].values:
            df = df[df["age"] == "Y20-64"]

    df = df[["geo", "time", "value"]].rename(columns={
        "geo":   "country_code",
        "time":  "year",
        "value": "employed_thousands",
    })
    df["year"] = df["year"].astype(int)
    df.to_csv(RAW_EMP_FILE, index=False)
    print(f"  Saved {RAW_EMP_FILE}  ({len(df)} rows)")


if __name__ == "__main__":
    print("Downloading raw datasets from Eurostat...\n")
    save_gdp()
    save_household_consumption()
    save_govt_consumption()
    save_population()
    save_employment()
    print("\nAll raw files saved to data/raw/")
    print("Hand off to Person 3 (analysis/)")
