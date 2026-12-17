# =============================================================================
# analysis/merge.py — PERSON 3
# Joins all 5 cleaned datasets on (country_code, year).
# Input:  calls clean.py functions
# Output: merged DataFrame with all raw columns
# =============================================================================

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COL_COUNTRY_CODE, COL_YEAR

from analysis.clean import (
    clean_gdp,
    clean_household_consumption,
    clean_govt_consumption,
    clean_population,
    clean_employment,
)


def merge_all():
    """
    Inner-join all 5 datasets on (country_code, year).
    Only keeps rows where ALL 5 datasets have a value.
    Returns a DataFrame with columns defined in config.py.
    """
    print("Merging datasets...\n")

    gdp   = clean_gdp()
    hh    = clean_household_consumption()
    govt  = clean_govt_consumption()
    pop   = clean_population()
    emp   = clean_employment()

    merge_keys = [COL_COUNTRY_CODE, COL_YEAR]

    merged = (
        gdp
        .merge(hh,   on=merge_keys, how="inner")
        .merge(govt, on=merge_keys, how="inner")
        .merge(pop,  on=merge_keys, how="inner")
        .merge(emp,  on=merge_keys, how="inner")
    )

    merged = merged.sort_values([COL_COUNTRY_CODE, COL_YEAR]).reset_index(drop=True)

    print(f"\nMerged result: {len(merged)} rows | "
          f"{merged[COL_COUNTRY_CODE].nunique()} countries | "
          f"years {merged[COL_YEAR].min()}–{merged[COL_YEAR].max()}")

    return merged


if __name__ == "__main__":
    df = merge_all()
    print(df.head(10).to_string())
    print("\nMerge complete. Run metrics.py next.")
