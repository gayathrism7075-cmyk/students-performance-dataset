"""Explore the first 10 rows of the student performance CSV."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "raw" / "StudentsPerformance.csv"
SCORE_COLUMNS = ["math score", "reading score", "writing score"]
GROUP_COLUMNS = [
    "gender",
    "test preparation course",
    "parental level of education",
]


def load_sample(csv_path: Path) -> pd.DataFrame:
    """Load at most the first 10 data records from a CSV."""
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {csv_path}\n"
            "Place StudentsPerformance.csv in data/raw/ or pass its path with --csv."
        )

    sample = pd.read_csv(csv_path, nrows=10)
    if sample.empty:
        raise ValueError(f"Dataset contains no data rows: {csv_path}")
    return sample


def explore(sample: pd.DataFrame) -> None:
    """Print schema, data-quality checks, and descriptive summaries."""
    print("SAMPLE OVERVIEW (first 10 data rows maximum)")
    print(f"Rows: {len(sample)}")
    print(f"Columns: {len(sample.columns)}")
    print("\nPreview:")
    print(sample.to_string(index=False))

    print("\nCOLUMN NAMES AND DATA TYPES:")
    print(sample.dtypes.to_string())

    print("\nMISSING VALUES BY COLUMN:")
    print(sample.isna().sum().to_string())

    numeric = sample.select_dtypes(include="number")
    if not numeric.empty:
        print("\nNUMERIC DESCRIPTIVE STATISTICS:")
        print(numeric.describe().to_string())
    else:
        print("\nNo numeric columns were detected.")

    categorical = sample.select_dtypes(exclude="number")
    if not categorical.empty:
        print("\nCATEGORICAL VALUE COUNTS:")
        for column in categorical.columns:
            print(f"\n{column}:")
            print(sample[column].value_counts(dropna=False).to_string())

    available_scores = [column for column in SCORE_COLUMNS if column in sample.columns]
    if available_scores:
        scores = sample[available_scores].apply(pd.to_numeric, errors="coerce")
        print("\nSUBJECT SCORE SUMMARY (invalid/missing values excluded):")
        print(scores.agg(["count", "mean", "median", "min", "max"]).to_string())

        for group_column in GROUP_COLUMNS:
            if group_column in sample.columns:
                grouped = sample.assign(**scores).groupby(
                    group_column, dropna=False
                )[available_scores]
                print(f"\nMEAN SUBJECT SCORES BY {group_column}:")
                print(grouped.mean().to_string())
                print("\nGROUP COUNTS:")
                print(sample[group_column].value_counts(dropna=False).to_string())
    else:
        print(
            "\nSubject-specific summaries unavailable: none of the expected "
            f"score columns were found ({', '.join(SCORE_COLUMNS)})."
        )

    print(
        "\nInterpretation note: findings describe only this sample of at most "
        "10 records and are not generalizable."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Explore up to the first 10 rows of a student performance CSV."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help=f"CSV path (default: {DEFAULT_CSV_PATH})",
    )
    args = parser.parse_args()
    explore(load_sample(args.csv))


if __name__ == "__main__":
    main()
