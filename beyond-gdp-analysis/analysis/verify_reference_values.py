"""
Dev-only sanity check: confirms metrics.py reproduces EVERY reference
value in the project spec's "REFERENCE VALUES (Germany 2022)" section,
within floating-point rounding tolerance. Run this after any change to
clean.py / merge.py / metrics.py, and again once real raw data replaces
the mock files.
"""

from metrics import build_final_dataset

EXPECTED = {
    "gdp_meur": 4_010_630,
    "hh_consumption_meur": 2_039_004,
    "govt_consumption_meur": 867_494,
    "population": 83_237_124,
    # spec gives employment as 40402000 persons -> thousands:
    "employed_thousands": 40_402,
    "gdp_per_capita": 48_181,
    "hh_spend_per_capita": 24_494,
    "govt_spend_per_capita": 10_421,
    "hh_share_gdp": 0.508,
    "govt_share_gdp": 0.216,
    "employment_rate": 0.485,
    "output_per_worker": 99_230,
}

# Relative tolerance -- spec's reference values are themselves rounded
# (e.g. "48181 EUR", "50.8%"), so exact equality isn't expected.
REL_TOL = 0.002


def main():
    df = build_final_dataset()
    row = df[(df["country_code"] == "DE") & (df["year"] == 2022)]
    assert len(row) == 1, f"expected exactly 1 DE/2022 row, found {len(row)}"
    row = row.iloc[0]

    print("\nChecking DE 2022 against spec reference values:")
    print(f"{'metric':<24}{'expected':>16}{'got':>16}{'status':>10}")

    all_ok = True
    for metric, expected in EXPECTED.items():
        got = row[metric]
        rel_err = abs(got - expected) / abs(expected) if expected else abs(got)
        ok = rel_err <= REL_TOL
        all_ok &= ok
        status = "OK" if ok else "MISMATCH"
        print(f"{metric:<24}{expected:>16,.3f}{got:>16,.3f}{status:>10}")

    print("\n" + ("ALL REFERENCE VALUES MATCH" if all_ok else "SOME VALUES DO NOT MATCH"))
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
