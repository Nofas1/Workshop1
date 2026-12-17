import pandas as pd
from clean import (
    clean_gdp,
    clean_govt_consumption,
    clean_household_consumption,
    clean_employment,
    clean_productivity,
)


def merge_datasets(data_dir: str = ".") -> pd.DataFrame:
    """Merge cleaned Eurostat datasets on (country_code, year)."""
    gdp = clean_gdp(data_dir)
    hh = clean_household_consumption(data_dir)
    govt = clean_govt_consumption(data_dir)
    emp = clean_employment(data_dir)
    prod = clean_productivity(data_dir)

    merged = gdp.merge(hh, on=["country_code", "year"], how="inner")
    merged = merged.merge(govt, on=["country_code", "year"], how="inner")
    merged = merged.merge(emp, on=["country_code", "year"], how="left")
    merged = merged.merge(prod, on=["country_code", "year"], how="left")

    return merged.sort_values(["country_code", "year"]).reset_index(drop=True)
