import os
import pandas as pd
from merge import merge_datasets


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Beyond GDP derived metrics from merged national accounts data."""
    out = df.copy()
    out["hh_share_gdp"] = out["hh_consumption_meur"] / out["gdp_meur"]
    out["govt_share_gdp"] = out["govt_consumption_meur"] / out["gdp_meur"]
    out["hh_to_govt_ratio"] = out["hh_consumption_meur"] / out["govt_consumption_meur"]

    if "employed_thousands" in out.columns:
        out["output_per_worker"] = (out["gdp_meur"] * 1_000_000) / (
            out["employed_thousands"] * 1_000
        )

    return out


if __name__ == "__main__":
    data_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
    )
    merged = merge_datasets(data_dir)
    final_df = compute_metrics(merged)

    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "final_dataset.csv")
    final_df.to_csv(output_path, index=False)
    print(f"Saved {len(final_df)} rows to {output_path}")
