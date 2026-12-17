# =============================================================================
# config.py — SHARED CONSTANTS
# Everyone on the team imports from here.
# DO NOT rename anything without telling the whole team.
# =============================================================================

# --- Eurostat API ---
EUROSTAT_BASE = (
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
)

# --- Eurostat dataset codes ---
DATASET_GDP        = "nama_10_gdp"   # GDP + govt consumption
DATASET_HH         = "nama_10_fcs"   # Household consumption breakdown
DATASET_POPULATION = "demo_pjan"     # Population on 1 January
DATASET_EMPLOYMENT = "lfsi_emp_a"    # Employment by sex and age (LFS)

# --- Eurostat indicator codes ---
NA_GDP             = "B1GQ"          # Gross domestic product at market prices
NA_HH_CONSUMPTION  = "P31_S14"       # Household final consumption expenditure
NA_GOVT_CONSUMPTION = "P3_S13"       # General government final consumption
NA_POP_AGE         = "TOTAL"         # Total population (all ages)
NA_EMP_INDICATOR   = "EMP_LFS"       # Total employment, resident concept (LFS)

# --- Eurostat unit codes ---
UNIT_CURRENT_MEUR  = "CP_MEUR"       # Current prices, million euros
UNIT_POPULATION    = "NR"            # Number of persons
UNIT_EMPLOYMENT    = "THS_PER"       # Thousands of persons

# --- EU/EEA country codes to include (Eurostat 2-letter codes) ---
EU_COUNTRIES = [
    "AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "ES",
    "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT",
    "NL", "PL", "PT", "RO", "SE", "SI", "SK",
]

# Full country names keyed by Eurostat code
COUNTRY_NAMES = {
    "AT": "Austria",       "BE": "Belgium",      "BG": "Bulgaria",
    "CY": "Cyprus",        "CZ": "Czechia",      "DE": "Germany",
    "DK": "Denmark",       "EE": "Estonia",      "EL": "Greece",
    "ES": "Spain",         "FI": "Finland",      "FR": "France",
    "HR": "Croatia",       "HU": "Hungary",      "IE": "Ireland",
    "IT": "Italy",         "LT": "Lithuania",    "LU": "Luxembourg",
    "LV": "Latvia",        "MT": "Malta",        "NL": "Netherlands",
    "PL": "Poland",        "PT": "Portugal",     "RO": "Romania",
    "SE": "Sweden",        "SI": "Slovenia",     "SK": "Slovakia",
}

# --- File paths (relative to project root) ---
RAW_DIR           = "data/raw"
OUTPUT_DIR        = "analysis/output"
FINAL_DATASET     = "analysis/output/final_dataset.csv"

RAW_GDP_FILE      = "data/raw/gdp.csv"
RAW_HH_FILE       = "data/raw/household_consumption.csv"
RAW_GOVT_FILE     = "data/raw/govt_consumption.csv"
RAW_POP_FILE      = "data/raw/population.csv"
RAW_EMP_FILE      = "data/raw/employment.csv"

# --- Column names in final_dataset.csv ---
# Person 3 writes these; Person 4 reads these. Use these constants everywhere.
COL_COUNTRY_CODE        = "country_code"
COL_COUNTRY_NAME        = "country_name"
COL_YEAR                = "year"
COL_GDP_MEUR            = "gdp_meur"
COL_HH_CONSUMPTION_MEUR = "hh_consumption_meur"
COL_GOVT_CONSUMPTION_MEUR = "govt_consumption_meur"
COL_POPULATION          = "population"
COL_EMPLOYED_THOUSANDS  = "employed_thousands"
COL_GDP_PER_CAPITA      = "gdp_per_capita"
COL_HH_SPEND_PER_CAPITA = "hh_spend_per_capita"
COL_GOVT_SPEND_PER_CAPITA = "govt_spend_per_capita"
COL_HH_SHARE_GDP        = "hh_share_gdp"
COL_GOVT_SHARE_GDP      = "govt_share_gdp"
COL_EMPLOYMENT_RATE     = "employment_rate"
COL_OUTPUT_PER_WORKER   = "output_per_worker"

# Ordered list of all metric columns (used by API for validation)
METRIC_COLUMNS = [
    COL_GDP_PER_CAPITA,
    COL_HH_SPEND_PER_CAPITA,
    COL_GOVT_SPEND_PER_CAPITA,
    COL_HH_SHARE_GDP,
    COL_GOVT_SHARE_GDP,
    COL_EMPLOYMENT_RATE,
    COL_OUTPUT_PER_WORKER,
]

# --- Germany 2022 reference values (use to sanity-check your code) ---
REFERENCE = {
    "country_code":           "DE",
    "year":                   2022,
    "gdp_meur":               4_010_630.0,
    "hh_consumption_meur":    2_039_004.0,
    "govt_consumption_meur":  867_494.0,
    "population":             83_237_124,
    "employed_thousands":     40_402.0,
    "gdp_per_capita":         48_181.0,
    "hh_spend_per_capita":    24_494.0,
    "govt_spend_per_capita":  10_421.0,
    "hh_share_gdp":           0.508,
    "govt_share_gdp":         0.216,
    "employment_rate":        0.485,
    "output_per_worker":      99_230.0,
}
