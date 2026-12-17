# =============================================================================
# analysis/clean.py — PERSON 3
# Loads each raw CSV, filters to EU countries, drops bad rows.
# Input:  data/raw/*.csv  (written by Person 2 / fetch_data.py)
# Output: returns cleaned DataFrames (called by merge.py)
# =============================================================================

import sys
import os
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    EU_COUNTRIES, COUNTRY_NAMES,
    RAW_GDP_FILE, RAW_HH_FILE, RAW_GOVT_FILE, RAW_POP_FILE, RAW_EMP_FILE,
    COL_COUNTRY_CODE, COL_COUNTRY_NAME, COL_YEAR,
    COL_GDP_MEUR, COL_HH_CONSUMPTION_MEUR, COL_GOVT_CONSUMPTION_MEUR,
    COL_POPULATION, COL_EMPLOYED_THOUSANDS,
)

MIN_YEAR = 2000   # Only keep years from 2000 onward
MAX_YEAR = 2024


def _base_clean(df, value_col):
    """Filter to EU countries, valid years, drop nulls. Returns clean df."""
    df = df.copy()
    df[COL_COUNTRY_CODE] = df[COL_COUNTRY_CODE].str.strip().str.upper()
    df = df[df[COL_COUNTRY_CODE].isin(EU_COUNTRIES)]
    df = df[(df[COL_YEAR] >= MIN_YEAR) & (df[COL_YEAR] <= MAX_YEAR)]
    df = df.dropna(subset=[value_col])
    df = df[df[value_col] > 0]
    df = df.drop_duplicates(subset=[COL_COUNTRY_CODE, COL_YEAR])
    df = df.sort_values([COL_COUNTRY_CODE, COL_YEAR]).reset_index(drop=True)
    return df


def clean_gdp():
    df = pd.read_csv(RAW_GDP_FILE)
    df = df.rename(columns={"country_code": COL_COUNTRY_CODE, "year": COL_YEAR})
    df[COL_YEAR] = df[COL_YEAR].astype(int)
    df = _base_clean(df, COL_GDP_MEUR)
    df[COL_COUNTRY_NAME] = df[COL_COUNTRY_CODE].map(COUNTRY_NAMES)
    print(f"  GDP: {len(df)} rows, {df[COL_COUNTRY_CODE].nunique()} countries")
    return df[[COL_COUNTRY_CODE, COL_COUNTRY_NAME, COL_YEAR, COL_GDP_MEUR]]


def clean_household_consumption():
    df = pd.read_csv(RAW_HH_FILE)
    df = df.rename(columns={"country_code": COL_COUNTRY_CODE, "year": COL_YEAR})
    df[COL_YEAR] = df[COL_YEAR].astype(int)
    df = _base_clean(df, COL_HH_CONSUMPTION_MEUR)
    print(f"  HH Consumption: {len(df)} rows, {df[COL_COUNTRY_CODE].nunique()} countries")
    return df[[COL_COUNTRY_CODE, COL_YEAR, COL_HH_CONSUMPTION_MEUR]]


def clean_govt_consumption():
    df = pd.read_csv(RAW_GOVT_FILE)
    df = df.rename(columns={"country_code": COL_COUNTRY_CODE, "year": COL_YEAR})
    df[COL_YEAR] = df[COL_YEAR].astype(int)
    df = _base_clean(df, COL_GOVT_CONSUMPTION_MEUR)
    print(f"  Govt Consumption: {len(df)} rows, {df[COL_COUNTRY_CODE].nunique()} countries")
    return df[[COL_COUNTRY_CODE, COL_YEAR, COL_GOVT_CONSUMPTION_MEUR]]


def clean_population():
    df = pd.read_csv(RAW_POP_FILE)
    df = df.rename(columns={"country_code": COL_COUNTRY_CODE, "year": COL_YEAR})
    df[COL_YEAR] = df[COL_YEAR].astype(int)
    df[COL_POPULATION] = pd.to_numeric(df[COL_POPULATION], errors="coerce").astype("Int64")
    df = _base_clean(df, COL_POPULATION)
    print(f"  Population: {len(df)} rows, {df[COL_COUNTRY_CODE].nunique()} countries")
    return df[[COL_COUNTRY_CODE, COL_YEAR, COL_POPULATION]]


def clean_employment():
    df = pd.read_csv(RAW_EMP_FILE)
    df = df.rename(columns={"country_code": COL_COUNTRY_CODE, "year": COL_YEAR})
    df[COL_YEAR] = df[COL_YEAR].astype(int)
    df = _base_clean(df, COL_EMPLOYED_THOUSANDS)
    print(f"  Employment: {len(df)} rows, {df[COL_COUNTRY_CODE].nunique()} countries")
    return df[[COL_COUNTRY_CODE, COL_YEAR, COL_EMPLOYED_THOUSANDS]]


if __name__ == "__main__":
    print("Running clean.py standalone test...\n")
    clean_gdp()
    clean_household_consumption()
    clean_govt_consumption()
    clean_population()
    clean_employment()
    print("\nAll datasets clean. Run merge.py next.")
