"""
merge.py

Joins the 5 cleaned datasets (from clean.py) into a single
country + year table, and attaches country_name.

Join strategy: inner join on (country_code, year) across all 5 datasets.
We use an inner join rather than outer because every derived metric in
metrics.py needs all 5 raw values simultaneously -- a row missing even
one input can't produce a complete metrics row anyway, and FINAL DATASET
SCHEMA in the project spec implies every column is populated. Rows that
fall out of the inner join (e.g. a country/year present in only some of
the 5 datasets) are reported, not silently dropped.
"""

from __future__ import annotations

from functools import reduce

import pandas as pd

from clean import load_all, load_country_names


def merge_all() -> pd.DataFrame:
    datasets = load_all()  # {value_col: df[country_code, year, value_col]}

    frames = list(datasets.values())
    merged = reduce(
        lambda left, right: pd.merge(left, right, on=["country_code", "year"], how="inner"),
        frames,
    )

    # Report what got dropped by the inner join, per input dataset, so a
    # missing country/year combo is visible rather than silently vanishing.
    merged_keys = set(zip(merged["country_code"], merged["year"]))
    for name, df in datasets.items():
        this_keys = set(zip(df["country_code"], df["year"]))
        missing = this_keys - merged_keys
        if missing:
            print(f"[merge] {len(missing)} (country, year) pair(s) in {name} "
                  f"not present in all 5 datasets, dropped from final merge")

    names = load_country_names()
    merged = merged.merge(names, on="country_code", how="left")

    # Column order matching FINAL DATASET SCHEMA (raw columns only;
    # derived metric columns are added by metrics.py)
    cols = [
        "country_code",
        "country_name",
        "year",
        "gdp_meur",
        "hh_consumption_meur",
        "govt_consumption_meur",
        "population",
        "employed_thousands",
    ]
    merged = merged[cols].sort_values(["country_code", "year"]).reset_index(drop=True)
    return merged


if __name__ == "__main__":
    df = merge_all()
    print(f"\nmerged: {len(df)} rows, {df['country_code'].nunique()} countries, "
          f"years {df['year'].min()}-{df['year'].max()}")
    print(df.head(10).to_string(index=False))
