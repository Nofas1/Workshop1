# =============================================================================
# analysis/run_pipeline.py — PERSON 3
# One command to run the full analysis pipeline.
# Run from project root: python analysis/run_pipeline.py
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis.merge   import merge_all
from analysis.metrics import compute_metrics, save_final, verify_reference

if __name__ == "__main__":
    print("=" * 60)
    print("Beyond GDP — Analysis Pipeline")
    print("=" * 60)

    print("\n[1/3] Cleaning and merging raw datasets...")
    merged = merge_all()

    print("\n[2/3] Computing derived metrics...")
    final = compute_metrics(merged)

    print("\n[3/3] Verifying reference values (Germany 2022)...")
    verify_reference(final)

    save_final(final)

    print("\n" + "=" * 60)
    print("Pipeline complete.")
    print("Output: analysis/output/final_dataset.csv")
    print("Next: run the API with  uvicorn app.api:app --reload")
    print("=" * 60)
