"""Build a Markdown project report from the processed sample and results."""

from __future__ import annotations

import pandas as pd

from .preprocess_data import SCORE_COLUMNS


MEASURES = SCORE_COLUMNS + ["average score"]
GROUP_COLUMNS = [
    "gender",
    "test preparation course",
    "parental level of education",
]


def _format_number(value: object) -> str:
    if pd.isna(value):
        return "N/A"
    return f"{float(value):.1f}"


def _escape_cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def build_final_report(
    sample: pd.DataFrame,
    descriptive_statistics: pd.DataFrame,
    group_comparisons: pd.DataFrame,
    insights: list[str],
    chart_paths: list[str],
    missing_before: dict[str, int],
    exact_duplicates: int,
    normalized_duplicates: int,
    category_values_changed: int,
) -> str:
    """Return a Markdown final report with observed results and scope limits."""
    nonzero_missing = [
        f"{column}: {count}"
        for column, count in missing_before.items()
        if count
    ]
    missing_summary = "; ".join(nonzero_missing) if nonzero_missing else "None"

    lines = [
        "# Student Academic Performance Analysis Dashboard",
        "",
        "## 1. Business problem statement",
        "",
        "Raw examination marks are difficult to interpret without summaries and "
        "visual comparisons. This prototype presents Mathematics, Reading, and "
        "Writing score patterns, plus descriptive comparisons by gender, test "
        "preparation, and parental education, to support further educational review.",
        "",
        "## 2. Data and scope",
        "",
        f"- Records analyzed: **{len(sample)}** (first 10 CSV data rows maximum).",
        "- Results describe this sample only and are not representative or generalizable.",
        "- Group differences and correlations are descriptive; they do not establish causation.",
        "",
        "## 3. Data preprocessing summary",
        "",
        f"- Missing values in the source sample: {missing_summary}.",
        f"- Exact duplicate rows before standardization: {exact_duplicates}.",
        f"- Duplicate rows after standardization: {normalized_duplicates}; records were retained.",
        f"- Text category cells standardized: {category_values_changed}.",
        "- Non-missing subject scores were validated as numeric values in the inclusive 0-100 range.",
        "- The per-record overall average is calculated only when all three subject scores are present.",
        f"- Complete overall averages: {int(sample['average score'].count())} of {len(sample)} records.",
        "",
        "## 4. Analysis results",
        "",
        "| Measure | Valid n | Mean | Std. dev. | Min | Median | Max |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for measure in MEASURES:
        lines.append(
            f"| {_escape_cell(measure)} "
            f"| {int(descriptive_statistics.loc['count', measure])} "
            f"| {_format_number(descriptive_statistics.loc['mean', measure])} "
            f"| {_format_number(descriptive_statistics.loc['std', measure])} "
            f"| {_format_number(descriptive_statistics.loc['min', measure])} "
            f"| {_format_number(descriptive_statistics.loc['50%', measure])} "
            f"| {_format_number(descriptive_statistics.loc['max', measure])} |"
        )

    for dimension in GROUP_COLUMNS:
        lines.extend(
            [
                "",
                f"### Group comparison: {_escape_cell(dimension)}",
                "",
                "| Category | Students | Mathematics | Reading | Writing | Overall |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        subset = group_comparisons[group_comparisons["dimension"] == dimension]
        for _, row in subset.iterrows():
            lines.append(
                f"| {_escape_cell(row['category'])} "
                f"| {int(row['student_count'])} "
                f"| {_format_number(row['math score mean'])} "
                f"| {_format_number(row['reading score mean'])} "
                f"| {_format_number(row['writing score mean'])} "
                f"| {_format_number(row['average score mean'])} |"
            )

    means = descriptive_statistics.loc["mean", SCORE_COLUMNS].dropna()
    if means.empty:
        conclusion = (
            "No subject-level conclusion can be drawn because the sample contains "
            "no valid subject scores."
        )
    else:
        conclusion = (
            f"In this sample, {means.idxmax()} had the highest average "
            f"({_format_number(means.max())}), while {means.idxmin()} had the "
            f"lowest ({_format_number(means.min())}). This is a sample-level "
            "observation only."
        )

    lines.extend(["", "## 5. Charts and visual insights", ""])
    lines.extend(f"- `{path}`" for path in chart_paths)
    lines.extend(["", "Observed sample insights:"])
    lines.extend(f"- {insight}" for insight in insights)
    lines.extend(["", "## 6. Conclusion and recommendations", "", conclusion, ""])
    lines.extend(
        [
            "1. Treat these results as a workflow prototype; do not use them to classify or make decisions about individual students.",
            "2. Supply an authorized, sufficiently large dataset and rerun the pipeline before drawing institutional conclusions.",
            "3. Use group comparisons to develop questions for further review, not as evidence that group characteristics cause score differences.",
            "4. Define and review any academic-support threshold with educators before adding a low-score flag.",
            "",
            "## 7. Limitations",
            "",
            "Only the first 10 records are included. Small group sizes make averages unstable, "
            "and missing scores reduce the valid count for affected measures. No causal, "
            "predictive, or population-level inference is made.",
            "",
        ]
    )
    return "\n".join(lines)
