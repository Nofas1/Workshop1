import os
import pandas as pd


def load_tsv(filepath: str) -> pd.DataFrame:
    """Load an Eurostat .tsv file into a long-format DataFrame."""
    df = pd.read_csv(filepath, sep="\t", dtype=str)
    df.columns = [c.strip() for c in df.columns]

    first_col = df.columns[0]
    dim_names = first_col.replace("\\TIME_PERIOD", "").split(",")

    dims = df[first_col].str.split(",", expand=True)
    dims.columns = dim_names

    year_cols = [c for c in df.columns[1:] if c.isdigit()]
    combined = pd.concat([dims, df[year_cols]], axis=1)

    long_df = combined.melt(
        id_vars=dim_names,
        value_vars=year_cols,
        var_name="year",
        value_name="value",
    )
    long_df["year"] = long_df["year"].astype(int)
    long_df["value"] = (
        long_df["value"]
        .astype(str)
        .str.strip()
        .str.replace(r"[^0-9.\-]", "", regex=True)
    )
    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
    return long_df.dropna(subset=["value"])


def clean_gdp(data_dir: str = ".") -> pd.DataFrame:
    df = load_tsv(os.path.join(data_dir, "estat_nama_10_gdp.tsv"))
    gdp = df[(df["na_item"] == "B1GQ") & (df["unit"] == "CP_MEUR")][
        ["geo", "year", "value"]
    ].rename(columns={"geo": "country_code", "value": "gdp_meur"})
    return gdp


def clean_govt_consumption(data_dir: str = ".") -> pd.DataFrame:
    df = load_tsv(os.path.join(data_dir, "estat_nama_10_gdp.tsv"))
    govt = df[(df["na_item"] == "P3_S13") & (df["unit"] == "CP_MEUR")][
        ["geo", "year", "value"]
    ].rename(columns={"geo": "country_code", "value": "govt_consumption_meur"})
    return govt


def clean_household_consumption(data_dir: str = ".") -> pd.DataFrame:
    df = load_tsv(os.path.join(data_dir, "estat_nama_10_fcs.tsv"))
    hh = df[(df["na_item"] == "P31_S14") & (df["unit"] == "CP_MEUR")][
        ["geo", "year", "value"]
    ].rename(columns={"geo": "country_code", "value": "hh_consumption_meur"})
    return hh


def clean_employment(data_dir: str = ".") -> pd.DataFrame:
    df = load_tsv(os.path.join(data_dir, "estat_nama_10_pe.tsv"))
    emp = df[(df["na_item"] == "EMP_DC") & (df["unit"] == "THS_PER")][
        ["geo", "year", "value"]
    ].rename(columns={"geo": "country_code", "value": "employed_thousands"})
    return emp


def clean_productivity(data_dir: str = ".") -> pd.DataFrame:
    df = load_tsv(os.path.join(data_dir, "estat_nama_10r_2nlp.tsv"))
    prod = df[(df["na_item"] == "NLPR_HW") & (df["unit"] == "EUR")][
        ["geo", "year", "value"]
    ].rename(columns={"geo": "country_code", "value": "labour_productivity_eur_hw"})
    return prod
