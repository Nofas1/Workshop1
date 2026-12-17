"""
metrics.py

Computes the 7 derived metrics defined in the project spec and writes
analysis/output/final_dataset.csv matching FINAL DATASET SCHEMA exactly.

    gdp_per_capita       = (gdp_meur * 1_000_000) / population
    hh_spend_per_capita  = (hh_consumption_meur * 1_000_000) / population
    govt_spend_per_capita= (govt_consumption_meur * 1_000_000) / population
    hh_share_gdp         = hh_consumption_meur / gdp_meur
    govt_share_gdp        = govt_consumption_meur / gdp_meur
    employment_rate       = (employed_thousands * 1000) / population
    output_per_worker     = (gdp_meur * 1_000_000) / (employed_thousands * 1000)

Employment is in THOUSANDS in the merged frame (employed_thousands) --
per the spec's "NOTE in thousands" / "multiply by 1000!" warning, the
*1000 conversion to persons happens here, inline in each formula that
needs persons, and nowhere else in the codebase.
"""

from __future__ import annotations

import os

import pandas as pd

from merge import merge_all

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "output", "final_dataset.csv")


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    employed_persons = df["employed_thousands"] * 1000

    df["gdp_per_capita"] = (df["gdp_meur"] * 1_000_000) / df["population"]
    df["hh_spend_per_capita"] = (df["hh_consumption_meur"] * 1_000_000) / df["population"]
    df["govt_spend_per_capita"] = (df["govt_consumption_meur"] * 1_000_000) / df["population"]
    df["hh_share_gdp"] = df["hh_consumption_meur"] / df["gdp_meur"]
    df["govt_share_gdp"] = df["govt_consumption_meur"] / df["gdp_meur"]
    df["employment_rate"] = employed_persons / df["population"]
    df["output_per_worker"] = (df["gdp_meur"] * 1_000_000) / employed_persons

    # Final column order per FINAL DATASET SCHEMA
    cols = [
        "country_code",
        "country_name",
        "year",
        "gdp_meur",
        "hh_consumption_meur",
        "govt_consumption_meur",
        "population",
        "employed_thousands",
        "gdp_per_capita",
        "hh_spend_per_capita",
        "govt_spend_per_capita",
        "hh_share_gdp",
        "govt_share_gdp",
        "employment_rate",
        "output_per_worker",
    ]
    return df[cols]


def build_final_dataset() -> pd.DataFrame:
    merged = merge_all()
    result = compute_metrics(merged)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    result.to_csv(OUTPUT_PATH, index=False)
    print(f"[metrics] wrote {OUTPUT_PATH} ({len(result)} rows)")
    return result


if __name__ == "__main__":
    build_final_dataset()
