"""Run the student performance CSV workflow from raw data to reports."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .analyze_data import analyze
from .preprocess_data import (
    DEFAULT_CSV_PATH,
    DEFAULT_OUTPUT_PATH,
    SCORE_COLUMNS,
    load_sample,
    preprocess,
)
from .reporting import build_final_report
from .visualize_data import create_charts, generate_insights


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"
DEFAULT_FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
CHARTS = [
    {
        "title": "Average score by subject",
        "filename": "subject_average_bar_first10.png",
        "description": "Bar chart of mean Mathematics, Reading, and Writing scores.",
    },
    {
        "title": "Subject score profiles by record",
        "filename": "score_profiles_line_first10.png",
        "description": "Line chart showing subject profiles for each sample record.",
    },
    {
        "title": "Subject score distributions",
        "filename": "subject_score_histogram_first10.png",
        "description": "Histogram comparing the three subject score distributions.",
    },
    {
        "title": "Mathematics vs Reading scores",
        "filename": "math_reading_scatter_first10.png",
        "description": "Scatter plot of Mathematics and Reading scores.",
    },
    {
        "title": "Gender composition",
        "filename": "gender_composition_pie_first10.png",
        "description": "Pie chart showing the gender categories in this sample.",
    },
]


@dataclass(frozen=True)
class PipelineResult:
    """Paths and sample size produced by one pipeline run."""

    records_processed: int
    processed_csv: Path
    descriptive_statistics_csv: Path
    group_comparisons_csv: Path
    chart_paths: tuple[Path, ...]
    insights_path: Path
    dashboard_data_path: Path
    final_report_path: Path


def run_pipeline(
    raw_csv_path: Path = DEFAULT_CSV_PATH,
    processed_csv_path: Path = DEFAULT_OUTPUT_PATH,
    reports_dir: Path = DEFAULT_REPORTS_DIR,
    figures_dir: Path = DEFAULT_FIGURES_DIR,
) -> PipelineResult:
    """Load, preprocess, analyze, and visualize the first 10 CSV records."""
    source_path = raw_csv_path.resolve()
    processed_path = processed_csv_path.resolve()
    reports_path = reports_dir.resolve()
    figures_path = figures_dir.resolve()

    if source_path == processed_path:
        raise ValueError("Processed output path must differ from the raw CSV path.")

    print(f"Loading up to 10 records from: {source_path}")
    raw_sample = load_sample(source_path)
    missing_before = {
        str(column): int(count)
        for column, count in raw_sample.isna().sum().items()
    }
    exact_duplicates = int(raw_sample.duplicated().sum())
    cleaned_sample = preprocess(raw_sample)
    normalized_duplicates = int(cleaned_sample.duplicated().sum())
    category_columns = raw_sample.select_dtypes(
        include=["object", "string", "category"]
    ).columns
    category_values_changed = sum(
        int(
            (
                raw_sample[column].notna()
                & raw_sample[column].astype(str).ne(cleaned_sample[column].astype(str))
            ).sum()
        )
        for column in category_columns
    )

    statistics, comparisons = analyze(cleaned_sample)
    insights = generate_insights(cleaned_sample)
    chart_paths = create_charts(cleaned_sample, figures_path)

    processed_path.parent.mkdir(parents=True, exist_ok=True)
    reports_path.mkdir(parents=True, exist_ok=True)
    cleaned_sample.to_csv(processed_path, index=False)

    statistics_path = reports_path / "descriptive_statistics_first10.csv"
    comparisons_path = reports_path / "group_comparisons_first10.csv"
    insights_path = reports_path / "visualization_insights_first10.txt"
    dashboard_data_path = reports_path / "dashboard_data.json"
    final_report_path = reports_path / "final_report.md"

    kpi_columns = [
        ("Mathematics", SCORE_COLUMNS[0]),
        ("Reading", SCORE_COLUMNS[1]),
        ("Writing", SCORE_COLUMNS[2]),
        ("Overall average", "average score"),
    ]
    kpis = []
    for label, column in kpi_columns:
        mean = cleaned_sample[column].mean()
        kpis.append(
            {
                "label": label,
                "mean": float(mean) if pd.notna(mean) else None,
                "validCount": int(cleaned_sample[column].count()),
            }
        )
    dashboard_data = {
        "recordCount": len(cleaned_sample),
        "scopeNotice": (
            "Prototype based on the first 10 records only; findings are "
            "descriptive and not generalizable."
        ),
        "kpis": kpis,
        "groupComparisons": json.loads(comparisons.to_json(orient="records")),
        "insights": insights,
        "charts": CHARTS,
    }

    statistics.to_csv(statistics_path)
    comparisons.to_csv(comparisons_path, index=False)
    insights_path.write_text("\n".join(insights) + "\n", encoding="utf-8")
    with dashboard_data_path.open("w", encoding="utf-8") as dashboard_file:
        json.dump(dashboard_data, dashboard_file, ensure_ascii=False, indent=2)
    final_report = build_final_report(
        sample=cleaned_sample,
        descriptive_statistics=statistics,
        group_comparisons=comparisons,
        insights=insights,
        chart_paths=[str(path) for path in chart_paths],
        missing_before=missing_before,
        exact_duplicates=exact_duplicates,
        normalized_duplicates=normalized_duplicates,
        category_values_changed=category_values_changed,
    )
    final_report_path.write_text(final_report, encoding="utf-8")

    print(f"\nData flow complete: {len(cleaned_sample)} records processed.")
    print(f"Cleaned CSV: {processed_path}")
    print(f"Descriptive statistics: {statistics_path}")
    print(f"Group comparisons: {comparisons_path}")
    for chart_path in chart_paths:
        print(f"Chart: {chart_path}")
    print(f"Visualization insights: {insights_path}")
    print(f"Dashboard data: {dashboard_data_path}")
    print(f"Final report: {final_report_path}")

    return PipelineResult(
        records_processed=len(cleaned_sample),
        processed_csv=processed_path,
        descriptive_statistics_csv=statistics_path,
        group_comparisons_csv=comparisons_path,
        chart_paths=tuple(chart_paths),
        insights_path=insights_path,
        dashboard_data_path=dashboard_data_path,
        final_report_path=final_report_path,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the complete student performance CSV backend pipeline."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help=f"Raw CSV path (default: {DEFAULT_CSV_PATH})",
    )
    parser.add_argument(
        "--processed-output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Cleaned CSV output (default: {DEFAULT_OUTPUT_PATH})",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=DEFAULT_REPORTS_DIR,
        help=f"Analysis report directory (default: {DEFAULT_REPORTS_DIR})",
    )
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=DEFAULT_FIGURES_DIR,
        help=f"Chart directory (default: {DEFAULT_FIGURES_DIR})",
    )
    args = parser.parse_args()
    run_pipeline(
        raw_csv_path=args.csv,
        processed_csv_path=args.processed_output,
        reports_dir=args.reports_dir,
        figures_dir=args.figures_dir,
    )


if __name__ == "__main__":
    main()
