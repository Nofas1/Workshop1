# =============================================================================
# app/api.py — PERSON 4
# FastAPI backend. Reads final_dataset.csv on startup and serves JSON.
# Run from project root: uvicorn app.api:app --reload
# API docs at: http://localhost:8000/docs
# =============================================================================

import sys
import os
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    FINAL_DATASET, METRIC_COLUMNS,
    COL_COUNTRY_CODE, COL_COUNTRY_NAME, COL_YEAR,
    COL_GDP_MEUR, COL_HH_CONSUMPTION_MEUR, COL_GOVT_CONSUMPTION_MEUR,
    COL_POPULATION, COL_EMPLOYED_THOUSANDS,
    COL_GDP_PER_CAPITA, COL_HH_SPEND_PER_CAPITA, COL_GOVT_SPEND_PER_CAPITA,
    COL_HH_SHARE_GDP, COL_GOVT_SHARE_GDP,
    COL_EMPLOYMENT_RATE, COL_OUTPUT_PER_WORKER,
)

app = FastAPI(
    title="Beyond GDP API",
    description="EU economic wellbeing metrics: what GDP doesn't tell you.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Load dataset once at startup
# ---------------------------------------------------------------------------
_df: pd.DataFrame = pd.DataFrame()

@app.on_event("startup")
def load_data():
    global _df
    path = Path(FINAL_DATASET)
    if not path.exists():
        print(f"WARNING: {FINAL_DATASET} not found. Run analysis/run_pipeline.py first.")
        return
    _df = pd.read_csv(path)
    _df[COL_YEAR] = _df[COL_YEAR].astype(int)
    print(f"Loaded {len(_df)} rows from {FINAL_DATASET}")


def _require_data():
    if _df.empty:
        raise HTTPException(503, "Dataset not loaded. Run analysis/run_pipeline.py first.")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/countries")
def get_countries():
    """List all country codes and names available in the dataset."""
    _require_data()
    countries = (
        _df[[COL_COUNTRY_CODE, COL_COUNTRY_NAME]]
        .drop_duplicates()
        .sort_values(COL_COUNTRY_NAME)
        .to_dict(orient="records")
    )
    return {"countries": countries}


@app.get("/api/country/{code}")
def get_country(code: str):
    """All years of data for one country (ISO 2-letter code, e.g. DE)."""
    _require_data()
    code = code.upper()
    rows = _df[_df[COL_COUNTRY_CODE] == code]
    if rows.empty:
        raise HTTPException(404, f"Country '{code}' not found.")
    return {
        "country_code": code,
        "country_name": rows.iloc[0][COL_COUNTRY_NAME],
        "data": rows.drop(columns=[COL_COUNTRY_CODE, COL_COUNTRY_NAME])
                     .to_dict(orient="records"),
    }


@app.get("/api/country/{code}/latest")
def get_country_latest(code: str):
    """Most recent year of data for one country — used for the country card."""
    _require_data()
    code = code.upper()
    rows = _df[_df[COL_COUNTRY_CODE] == code]
    if rows.empty:
        raise HTTPException(404, f"Country '{code}' not found.")
    latest = rows.loc[rows[COL_YEAR].idxmax()]
    return latest.to_dict()


@app.get("/api/compare")
def compare_countries(a: str, b: str, year: int = None):
    """Side-by-side comparison of two countries for a given year."""
    _require_data()
    a, b = a.upper(), b.upper()

    if year is None:
        # Use most recent year where BOTH countries have data
        years_a = set(_df[_df[COL_COUNTRY_CODE] == a][COL_YEAR])
        years_b = set(_df[_df[COL_COUNTRY_CODE] == b][COL_YEAR])
        common  = years_a & years_b
        if not common:
            raise HTTPException(404, f"No common years found for {a} and {b}.")
        year = max(common)

    def get_row(code):
        row = _df[(_df[COL_COUNTRY_CODE] == code) & (_df[COL_YEAR] == year)]
        if row.empty:
            raise HTTPException(404, f"No data for '{code}' in {year}.")
        return row.iloc[0].to_dict()

    return {
        "year":    year,
        "country_a": get_row(a),
        "country_b": get_row(b),
    }


@app.get("/api/ranking/{metric}")
def get_ranking(metric: str, year: int = None):
    """All countries ranked by a metric for a given year (descending)."""
    _require_data()
    if metric not in METRIC_COLUMNS:
        raise HTTPException(400, f"Unknown metric '{metric}'. Valid: {METRIC_COLUMNS}")

    if year is None:
        year = int(_df[COL_YEAR].max())

    rows = _df[_df[COL_YEAR] == year][[COL_COUNTRY_CODE, COL_COUNTRY_NAME, metric]]
    rows = rows.dropna(subset=[metric]).sort_values(metric, ascending=False)

    return {
        "metric": metric,
        "year":   year,
        "ranking": rows.to_dict(orient="records"),
    }


@app.get("/api/years")
def get_years():
    """List all years available in the dataset."""
    _require_data()
    years = sorted(_df[COL_YEAR].unique().tolist())
    return {"years": years}


# ---------------------------------------------------------------------------
# Serve frontend
# ---------------------------------------------------------------------------
FRONTEND_DIR = Path(__file__).parent / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/")
    def serve_frontend():
        return FileResponse(str(FRONTEND_DIR / "index.html"))
