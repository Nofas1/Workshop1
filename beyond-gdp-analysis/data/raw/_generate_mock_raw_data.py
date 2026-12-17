"""
DEV-ONLY STUB. Not part of the real pipeline.

Person 2 owns data/raw/*.csv in the real project — these files should come
from actual Eurostat API pulls (see PROJECT spec for exact API URLs).

This script exists only so Person 3 (analysis/) can build and test
clean.py / merge.py / metrics.py before the real raw data lands. It writes
CSVs in a simple, Eurostat-equivalent tidy shape:

    geo,time,value

which is exactly what you get after flattening Eurostat's JSON-stat
response (dimension="geo" x dimension="time" -> value). clean.py is
written against THIS shape, so swapping these files for real Eurostat
pulls (flattened the same way) requires no code changes.

Germany (DE) 2022 values are hard-set to match the project's verified
reference values exactly, so the pipeline's output can be checked against
them. Other countries/years are plausible but NOT real Eurostat figures —
replace this whole file's output once real data is available.
"""

import csv
import os

COUNTRIES = {
    "DE": "Germany",
    "FR": "France",
    "IT": "Italy",
    "ES": "Spain",
    "PL": "Poland",
    "NL": "Netherlands",
    "SE": "Sweden",
    "RO": "Romania",
}

YEARS = [2019, 2020, 2021, 2022]

# Verified reference values (Germany, 2022) from the project spec.
DE_2022 = {
    "gdp_meur": 4_010_630.0,
    "hh_consumption_meur": 2_039_004.0,
    "govt_consumption_meur": 867_494.0,
    "population": 83_237_124,
    "employed_thousands": 40_402.0,
}

# Rough, plausible (NOT real) multipliers vs. Germany 2022, just so the
# mock dataset has cross-country variation to exercise ranking/compare
# logic. These are illustrative placeholders only.
COUNTRY_SCALE = {
    "DE": 1.00,
    "FR": 0.68,
    "IT": 0.52,
    "ES": 0.36,
    "PL": 0.18,
    "NL": 0.23,
    "SE": 0.14,
    "RO": 0.08,
}

YEAR_GROWTH = {  # relative to 2022, applied multiplicatively
    2019: 0.90,
    2020: 0.86,  # pandemic dip
    2021: 0.92,
    2022: 1.00,
}


def build_series(base_2022_value):
    rows = []
    for code, scale in COUNTRY_SCALE.items():
        for year in YEARS:
            if code == "DE" and year == 2022:
                value = base_2022_value
            else:
                value = base_2022_value * scale * YEAR_GROWTH[year]
            rows.append((code, year, round(value, 1)))
    return rows


def write_csv(filename, rows, value_header):
    path = os.path.join(os.path.dirname(__file__), filename)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["geo", "time", value_header])
        for geo, time, value in rows:
            w.writerow([geo, time, value])
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    write_csv("gdp.csv", build_series(DE_2022["gdp_meur"]), "value")
    write_csv(
        "household_consumption.csv",
        build_series(DE_2022["hh_consumption_meur"]),
        "value",
    )
    write_csv(
        "govt_consumption.csv",
        build_series(DE_2022["govt_consumption_meur"]),
        "value",
    )
    write_csv("population.csv", build_series(DE_2022["population"]), "value")
    write_csv(
        "employment.csv", build_series(DE_2022["employed_thousands"]), "value"
    )

    # country_code -> country_name lookup, used by merge.py
    path = os.path.join(os.path.dirname(__file__), "country_names.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["country_code", "country_name"])
        for code, name in COUNTRIES.items():
            w.writerow([code, name])
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
