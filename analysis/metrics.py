# =============================================================================
# analysis/metrics.py — PERSON 3
# Computes all 7 derived metrics from the merged raw dataset.
# Input:  merge.merge_all() result
# Output: final_dataset.csv (analysis/output/final_dataset.csv)
# =============================================================================

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    OUTPUT_DIR, FINAL_DATASET,
    COL_COUNTRY_CODE, COL_COUNTRY_NAME, COL_YEAR,
    COL_GDP_MEUR, COL_HH_CONSUMPTION_MEUR, COL_GOVT_CONSUMPTION_MEUR,
    COL_POPULATION, COL_EMPLOYED_THOUSANDS,
    COL_GDP_PER_CAPITA, COL_HH_SPEND_PER_CAPITA, COL_GOVT_SPEND_PER_CAPITA,
    COL_HH_SHARE_GDP, COL_GOVT_SHARE_GDP,
    COL_EMPLOYMENT_RATE, COL_OUTPUT_PER_WORKER,
    REFERENCE,
)

os.makedirs(OUTPUT_DIR, exist_ok=True)


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add all 7 derived metric columns to the merged DataFrame.
    All monetary values in the raw data are in million EUR.
    Employment is in thousands of persons.
    Population is in persons.
    """
    df = df.copy()

    # Convert units to base (EUR, persons)
    gdp_eur  = df[COL_GDP_MEUR]            * 1_000_000
    hh_eur   = df[COL_HH_CONSUMPTION_MEUR] * 1_000_000
    govt_eur = df[COL_GOVT_CONSUMPTION_MEUR] * 1_000_000
    pop      = df[COL_POPULATION]
    emp      = df[COL_EMPLOYED_THOUSANDS]  * 1_000

    df[COL_GDP_PER_CAPITA]        = (gdp_eur  / pop).round(2)
    df[COL_HH_SPEND_PER_CAPITA]   = (hh_eur   / pop).round(2)
    df[COL_GOVT_SPEND_PER_CAPITA] = (govt_eur / pop).round(2)
    df[COL_HH_SHARE_GDP]          = (hh_eur   / gdp_eur).round(4)
    df[COL_GOVT_SHARE_GDP]        = (govt_eur / gdp_eur).round(4)
    df[COL_EMPLOYMENT_RATE]       = (emp      / pop).round(4)
    df[COL_OUTPUT_PER_WORKER]     = (gdp_eur  / emp).round(2)

    return df


def save_final(df: pd.DataFrame):
    """Write final_dataset.csv in the column order the API expects."""
    col_order = [
        COL_COUNTRY_CODE, COL_COUNTRY_NAME, COL_YEAR,
        COL_GDP_MEUR, COL_HH_CONSUMPTION_MEUR, COL_GOVT_CONSUMPTION_MEUR,
        COL_POPULATION, COL_EMPLOYED_THOUSANDS,
        COL_GDP_PER_CAPITA, COL_HH_SPEND_PER_CAPITA, COL_GOVT_SPEND_PER_CAPITA,
        COL_HH_SHARE_GDP, COL_GOVT_SHARE_GDP,
        COL_EMPLOYMENT_RATE, COL_OUTPUT_PER_WORKER,
    ]
    df[col_order].to_csv(FINAL_DATASET, index=False)
    print(f"Saved {FINAL_DATASET}  ({len(df)} rows)")


def verify_reference(df: pd.DataFrame):
    """Check Germany 2022 against known reference values. Prints PASS / FAIL."""
    ref = REFERENCE
    row = df[
        (df[COL_COUNTRY_CODE] == ref["country_code"]) &
        (df[COL_YEAR] == ref["year"])
    ]
    if row.empty:
        print("VERIFY: Germany 2022 not found in dataset — skipping check.")
        return

    row = row.iloc[0]
    checks = {
        COL_GDP_PER_CAPITA:        (ref["gdp_per_capita"],        2000),
        COL_HH_SPEND_PER_CAPITA:   (ref["hh_spend_per_capita"],   2000),
        COL_HH_SHARE_GDP:          (ref["hh_share_gdp"],          0.02),
        COL_EMPLOYMENT_RATE:       (ref["employment_rate"],        0.02),
    }
    all_pass = True
    for col, (expected, tolerance) in checks.items():
        actual = row[col]
        ok = abs(actual - expected) <= tolerance
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"  {status}  {col}: got {actual:.3f}, expected ~{expected:.3f}")

    if all_pass:
        print("\nAll reference checks passed.")
    else:
        print("\nSome checks failed — review unit conversions in metrics.py.")


if __name__ == "__main__":
    from analysis.merge import merge_all
    print("Running full metrics pipeline...\n")
    merged = merge_all()
    final  = compute_metrics(merged)
    print("\nVerifying against Germany 2022 reference values:")
    verify_reference(final)
    save_final(final)
    print("\nDone. final_dataset.csv is ready for the API.")
