"""Create descriptive charts and insights for the first 10 student records."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from .preprocess_data import SCORE_COLUMNS, load_sample, validate_scores


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "student_performance_first10_cleaned.csv"
)
DEFAULT_FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"

sns.set_theme(style="whitegrid", palette="deep")


def _save_figure(figure: plt.Figure, output_path: Path) -> None:
    figure.tight_layout()
    figure.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(figure)


def _chart_title(title: str, record_count: int) -> str:
    return f"{title}\nFirst {record_count} records; descriptive sample only"


def create_charts(data: pd.DataFrame, figures_dir: Path) -> list[Path]:
    """Create bar, line, histogram, scatter, and pie charts."""
    sample = validate_scores(data.copy())
    record_count = len(sample)
    means = sample[SCORE_COLUMNS].mean().dropna()
    if means.empty:
        raise ValueError("Cannot create score visualizations: all subject scores are missing.")

    figures_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []

    figure, axis = plt.subplots(figsize=(8, 5))
    sns.barplot(x=means.index, y=means.values, ax=axis, color=sns.color_palette()[0])
    axis.set_title(_chart_title("Average score by subject", record_count))
    axis.set_xlabel("Subject")
    axis.set_ylabel("Mean score")
    axis.set_ylim(0, 100)
    path = figures_dir / "subject_average_bar_first10.png"
    _save_figure(figure, path)
    outputs.append(path)

    figure, axis = plt.subplots(figsize=(9, 5))
    for row_index, row in sample[SCORE_COLUMNS].iterrows():
        axis.plot(
            SCORE_COLUMNS,
            row.values,
            marker="o",
            linewidth=1.5,
            alpha=0.75,
            label=f"Record {row_index + 1}",
        )
    axis.set_title(_chart_title("Subject score profiles by record", record_count))
    axis.set_xlabel("Subject")
    axis.set_ylabel("Score")
    axis.set_ylim(0, 100)
    axis.legend(title="CSV record", bbox_to_anchor=(1.02, 1), loc="upper left")
    path = figures_dir / "score_profiles_line_first10.png"
    _save_figure(figure, path)
    outputs.append(path)

    figure, axis = plt.subplots(figsize=(9, 5))
    bins = np.arange(0, 111, 10)
    for column in SCORE_COLUMNS:
        values = sample[column].dropna()
        if not values.empty:
            sns.histplot(
                values,
                bins=bins,
                element="step",
                fill=False,
                stat="count",
                label=column,
                ax=axis,
            )
    axis.set_title(_chart_title("Subject score distributions", record_count))
    axis.set_xlabel("Score")
    axis.set_ylabel("Record count")
    axis.set_xlim(0, 100)
    axis.legend(title="Subject")
    path = figures_dir / "subject_score_histogram_first10.png"
    _save_figure(figure, path)
    outputs.append(path)

    figure, axis = plt.subplots(figsize=(7, 5))
    pairs = sample[["math score", "reading score"]].dropna()
    if not pairs.empty:
        sns.scatterplot(
            data=pairs,
            x="math score",
            y="reading score",
            s=75,
            ax=axis,
        )
    else:
        axis.text(0.5, 0.5, "No complete Mathematics/Reading pairs", ha="center")
    axis.set_title(_chart_title("Mathematics vs Reading scores", record_count))
    axis.set_xlim(0, 100)
    axis.set_ylim(0, 100)
    path = figures_dir / "math_reading_scatter_first10.png"
    _save_figure(figure, path)
    outputs.append(path)

    figure, axis = plt.subplots(figsize=(7, 6))
    if "gender" not in sample:
        raise ValueError("Cannot create gender composition chart: 'gender' column is missing.")
    gender_counts = sample["gender"].fillna("(missing)").value_counts()
    axis.pie(
        gender_counts.values,
        labels=gender_counts.index.astype(str),
        autopct="%1.0f%%",
        startangle=90,
    )
    axis.set_title(_chart_title("Gender composition", record_count))
    path = figures_dir / "gender_composition_pie_first10.png"
    _save_figure(figure, path)
    outputs.append(path)

    return outputs


def generate_insights(data: pd.DataFrame) -> list[str]:
    """Summarize sample patterns without making causal or population claims."""
    sample = validate_scores(data.copy())
    means = sample[SCORE_COLUMNS].mean().dropna()
    if means.empty:
        raise ValueError("Cannot generate score insights: all subject scores are missing.")

    insights = [
        f"Highest subject average in this sample: {means.idxmax()} "
        f"({means.max():.1f}); lowest: {means.idxmin()} ({means.min():.1f}).",
        f"Subject-average difference between highest and lowest: "
        f"{means.max() - means.min():.1f} points.",
    ]

    pairs = sample[["math score", "reading score"]].dropna()
    if len(pairs) >= 2 and pairs.nunique().gt(1).all():
        correlation = pairs["math score"].corr(pairs["reading score"])
        insights.append(
            f"Mathematics/Reading Pearson correlation in these records: "
            f"{correlation:.2f} (descriptive only; not causal)."
        )
    else:
        insights.append(
            "Mathematics/Reading relationship could not be summarized reliably "
            "from the available complete score pairs."
        )

    if "gender" in sample:
        gender_counts = sample["gender"].fillna("(missing)").value_counts()
        most_common = gender_counts[gender_counts == gender_counts.max()]
        labels = ", ".join(str(value) for value in most_common.index)
        insights.append(
            f"Most represented gender category: {labels} "
            f"({int(gender_counts.max())} of {len(sample)} records)."
        )

    insights.append(
        f"All findings describe only {len(sample)} records (maximum 10); "
        "they are not generalizable to a wider student population."
    )
    return insights


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Visualize and summarize the first 10 preprocessed student records."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help=f"Preprocessed CSV path (default: {DEFAULT_INPUT_PATH})",
    )
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=DEFAULT_FIGURES_DIR,
        help=f"Directory for chart images (default: {DEFAULT_FIGURES_DIR})",
    )
    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=DEFAULT_REPORTS_DIR,
        help=f"Directory for insight text (default: {DEFAULT_REPORTS_DIR})",
    )
    args = parser.parse_args()

    sample = load_sample(args.input.resolve())
    figure_paths = create_charts(sample, args.figures_dir.resolve())
    insights = generate_insights(sample)
    reports_dir = args.reports_dir.resolve()
    reports_dir.mkdir(parents=True, exist_ok=True)
    insights_path = reports_dir / "visualization_insights_first10.txt"
    insights_path.write_text("\n".join(insights) + "\n", encoding="utf-8")

    print(f"Generated {len(figure_paths)} charts for {len(sample)} records:")
    for path in figure_paths:
        print(f"- {path}")
    print("\nVISUALIZATION INSIGHTS:")
    for insight in insights:
        print(f"- {insight}")
    print(f"\nSaved insights to: {insights_path}")


if __name__ == "__main__":
    main()
