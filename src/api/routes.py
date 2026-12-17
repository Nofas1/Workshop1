import csv
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1")


class DatasetInfo(BaseModel):
    id: str
    title: str
    file: str


class CountryInfo(BaseModel):
    code: str
    name: str


# Maps short API IDs to the project's source CSV files
DATASETS: Dict[str, DatasetInfo] = {
    "gdp": DatasetInfo(
        id="gdp",
        title="GDP and main components",
        file="estat_nama_10_gdp_2020_2024.csv",
    ),
    "final-consumption": DatasetInfo(
        id="final-consumption",
        title="Final consumption expenditure",
        file="estat_nama_10_fcs_2020_2024.csv",
    ),
    "employment-population": DatasetInfo(
        id="employment-population",
        title="Employment and population",
        file="estat_nama_10_pe_2020_2024.csv",
    ),
    "labour-productivity": DatasetInfo(
        id="labour-productivity",
        title="Nominal labour productivity",
        file="estat_nama_10r_2nlp_2020_2024.csv",
    ),
}

# These three countries are currently included in the datasets
COUNTRIES: List[CountryInfo] = [
    CountryInfo(code="PL", name="Poland"),
    CountryInfo(code="AT", name="Austria"),
    CountryInfo(code="ES", name="Spain"),
]
COUNTRY_CODES = {country.code for country in COUNTRIES}


def require_dataset(dataset_id: str) -> DatasetInfo:
    # Return 404 for an unknown ID
    dataset = DATASETS.get(dataset_id)
    if dataset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown dataset: {dataset_id}",
        )
    return dataset


def validate_country(country: Optional[str]) -> None:
    # If no country is provided, do not apply a country filter
    if country is not None and country not in COUNTRY_CODES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported country code: {country}",
        )


def read_dataset(dataset_id: str) -> List[Dict[str, str]]:
    dataset = require_dataset(dataset_id)
    file_path = Path(__file__).resolve().parents[2] / dataset.file
    if not file_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Dataset file not found: {dataset.file}",
        )

    with file_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Dataset file is empty: {dataset.file}",
            )
        return [
            {key: value or "" for key, value in row.items() if key is not None}
            for row in reader
        ]


def parse_value(raw_value: str) -> Tuple[Optional[float], Optional[str]]:
    parts = raw_value.strip().split()
    value_status = parts.pop() if parts and parts[-1] in {"p", "b"} else None
    if not parts or parts[0] == ":":
        return None, value_status

    try:
        return float(parts[0]), value_status
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Invalid numeric value in dataset: {raw_value}",
        ) from error


@router.get("/health", tags=["service"])
def health() -> Dict[str, str]:
    """Check that the API is running."""
    return {"status": "ok"}


@router.get("/datasets", response_model=List[DatasetInfo], tags=["metadata"])
def list_datasets() -> List[DatasetInfo]:
    """Return the list of available datasets."""
    return list(DATASETS.values())


@router.get("/countries", response_model=List[CountryInfo], tags=["metadata"])
def list_countries() -> List[CountryInfo]:
    """Return the list of countries supported by the project."""
    return COUNTRIES


@router.get("/indicators", tags=["data"])
def list_indicators(dataset: str = Query(..., description="Dataset ID")) -> List[str]:
    """Return unique indicator codes in a dataset."""
    rows = read_dataset(dataset)
    return sorted({row["na_item"] for row in rows if row.get("na_item")})


@router.get("/data/{dataset}", tags=["data"])
def get_data(
    dataset: str,
    country: Optional[str] = Query(None, description="Country code: PL, AT, or ES"),
    indicator: Optional[str] = Query(None, description="Indicator code"),
    unit: Optional[str] = Query(None, description="Unit of measure"),
    start_year: Optional[int] = Query(None, ge=2020, le=2024),
    end_year: Optional[int] = Query(None, ge=2020, le=2024),
) -> List[Dict[str, object]]:
    """Return dataset values matching the supplied filters."""
    validate_country(country)
    # Validate the range before reading and filtering the CSV
    if start_year is not None and end_year is not None and start_year > end_year:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="start_year must be less than or equal to end_year.",
        )

    first_year = start_year if start_year is not None else 2020
    last_year = end_year if end_year is not None else 2024
    result: List[Dict[str, object]] = []

    for row in read_dataset(dataset):
        if country is not None and row.get("geo") != country:
            continue
        if indicator is not None and row.get("na_item") != indicator:
            continue
        if unit is not None and row.get("unit") != unit:
            continue

        for year in range(first_year, last_year + 1):
            value, value_status = parse_value(row.get(str(year), ""))
            result.append(
                {
                    "country": row.get("geo"),
                    "indicator": row.get("na_item"),
                    "unit": row.get("unit"),
                    "year": year,
                    "value": value,
                    "status": value_status,
                }
            )

    return result


@router.get("/compare", tags=["data"])
def compare_countries(
    dataset: str = Query(..., description="Dataset ID"),
    indicator: str = Query(..., description="Indicator code"),
    unit: str = Query(..., description="Unit of measure"),
    countries: List[str] = Query(["PL", "AT", "ES"]),
) -> List[Dict[str, object]]:
    """Return values for the selected indicator and countries."""
    require_dataset(dataset)
    # Reject country codes that are not present in the project data
    unsupported_countries = sorted(set(countries) - COUNTRY_CODES)
    if unsupported_countries:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported country codes: {', '.join(unsupported_countries)}",
        )
    return [
        row
        for row in get_data(
            dataset,
            country=None,
            indicator=indicator,
            unit=unit,
            start_year=None,
            end_year=None,
        )
        if row["country"] in countries
    ]
