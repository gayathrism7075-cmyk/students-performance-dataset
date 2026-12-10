"""Summarize subject scores and group comparisons for the first 10 records."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .preprocess_data import SCORE_COLUMNS, load_sample, validate_scores


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "student_performance_first10_cleaned.csv"
)
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs" / "reports"
GROUP_COLUMNS = [
    "gender",
    "test preparation course",
    "parental level of education",
]


def analyze(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return descriptive statistics and sample-size-aware group comparisons."""
    required_groups = [column for column in GROUP_COLUMNS if column not in data]
    if required_groups:
        raise ValueError(
            "Dataset is missing required comparison columns: "
            + ", ".join(required_groups)
        )

    sample = validate_scores(data.copy())
    sample["average score"] = sample[SCORE_COLUMNS].mean(axis=1, skipna=False)
    measures = SCORE_COLUMNS + ["average score"]
    descriptive_statistics = sample[measures].describe().rename_axis("measure")

    comparison_rows: list[dict[str, object]] = []
    for dimension in GROUP_COLUMNS:
        for category, group in sample.groupby(dimension, dropna=False, sort=True):
            row: dict[str, object] = {
                "dimension": dimension,
                "category": "(missing)" if pd.isna(category) else category,
                "student_count": len(group),
            }
            for measure in measures:
                row[f"{measure} count"] = int(group[measure].count())
                row[f"{measure} mean"] = group[measure].mean()
            comparison_rows.append(row)

    group_comparisons = pd.DataFrame(comparison_rows)
    return descriptive_statistics, group_comparisons


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze up to the first 10 preprocessed student records."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help=f"Preprocessed CSV path (default: {DEFAULT_INPUT_PATH})",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory for analysis tables (default: {DEFAULT_OUTPUT_DIR})",
    )
    args = parser.parse_args()

    sample = load_sample(args.input.resolve())
    descriptive_statistics, group_comparisons = analyze(sample)
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    statistics_path = output_dir / "descriptive_statistics_first10.csv"
    comparisons_path = output_dir / "group_comparisons_first10.csv"
    descriptive_statistics.to_csv(statistics_path)
    group_comparisons.to_csv(comparisons_path, index=False)

    print(f"Analyzed records: {len(sample)} (maximum 10)")
    print("\nDESCRIPTIVE STATISTICS:")
    print(descriptive_statistics.to_string())
    print("\nGROUP COMPARISONS (counts and mean scores):")
    print(group_comparisons.to_string(index=False))
    print(
        "\nInterpretation note: findings describe only this sample and are not "
        "generalizable. Group differences are descriptive, not causal."
    )
    print(f"\nSaved statistics to: {statistics_path}")
    print(f"Saved group comparisons to: {comparisons_path}")


if __name__ == "__main__":
    main()
