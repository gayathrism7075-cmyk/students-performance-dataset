"""Validate and standardize the first 10 student performance records."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV_PATH = PROJECT_ROOT / "data" / "raw" / "StudentsPerformance.csv"
DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "student_performance_first10_cleaned.csv"
)
SCORE_COLUMNS = ["math score", "reading score", "writing score"]

CATEGORY_ALIASES = {
    "gender": {},
    "race/ethnicity": {},
    "parental level of education": {
        "associate degree": "associate's degree",
        "associates degree": "associate's degree",
        "bachelor degree": "bachelor's degree",
        "bachelors degree": "bachelor's degree",
        "master degree": "master's degree",
        "masters degree": "master's degree",
        "some highschool": "some high school",
    },
    "lunch": {},
    "test preparation course": {},
}

EXPECTED_CATEGORIES = {
    "gender": {"female", "male"},
    "race/ethnicity": {"group a", "group b", "group c", "group d", "group e"},
    "parental level of education": {
        "associate's degree",
        "bachelor's degree",
        "high school",
        "master's degree",
        "some college",
        "some high school",
    },
    "lunch": {"free/reduced", "standard"},
    "test preparation course": {"completed", "none"},
}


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

    missing_columns = [column for column in SCORE_COLUMNS if column not in sample]
    if missing_columns:
        raise ValueError(
            "Dataset is missing required score columns: "
            + ", ".join(missing_columns)
        )
    return sample


def standardize_categories(data: pd.DataFrame) -> pd.DataFrame:
    """Trim and case-normalize text categories, applying explicit known aliases."""
    cleaned = data.copy()
    text_columns = cleaned.select_dtypes(
        include=["object", "string", "category"]
    ).columns

    for column in text_columns:
        aliases = CATEGORY_ALIASES.get(column, {})

        def normalize(value: object) -> object:
            if pd.isna(value):
                return value
            normalized = re.sub(r"\s+", " ", str(value)).strip().casefold()
            return aliases.get(normalized, normalized)

        cleaned[column] = cleaned[column].map(normalize)
    return cleaned


def validate_scores(data: pd.DataFrame) -> pd.DataFrame:
    """Convert score fields to numeric and reject invalid or out-of-range values."""
    cleaned = data.copy()
    problems: list[str] = []

    for column in SCORE_COLUMNS:
        original = cleaned[column]
        numeric = pd.to_numeric(original, errors="coerce")
        invalid = original.notna() & numeric.isna()
        out_of_range = numeric.notna() & ~numeric.between(0, 100)

        for index in cleaned.index[invalid]:
            problems.append(
                f"CSV row {index + 2}, {column}: not numeric ({original.loc[index]!r})"
            )
        for index in cleaned.index[out_of_range]:
            problems.append(
                f"CSV row {index + 2}, {column}: outside 0-100 "
                f"({numeric.loc[index]!r})"
            )
        cleaned[column] = numeric

    if problems:
        raise ValueError("Invalid examination scores:\n- " + "\n- ".join(problems))
    return cleaned


def preprocess(data: pd.DataFrame) -> pd.DataFrame:
    """Clean categories and scores, reporting missingness and duplicates."""
    missing_before = data.isna().sum().to_dict()
    exact_duplicates = int(data.duplicated().sum())
    cleaned = standardize_categories(data)
    cleaned = validate_scores(cleaned)
    normalized_duplicates = int(cleaned.duplicated().sum())
    cleaned["average score"] = cleaned[SCORE_COLUMNS].mean(axis=1, skipna=False)

    print("MISSING VALUES BEFORE CLEANING:")
    print(pd.Series(missing_before).to_string())
    print(f"\nExact duplicate rows before standardization: {exact_duplicates}")
    print(
        "Duplicate rows after standardization "
        f"(records retained): {normalized_duplicates}"
    )

    text_columns = cleaned.select_dtypes(
        include=["object", "string", "category"]
    ).columns
    print("\nCATEGORY SPELLING/CASING CHECK:")
    for column in text_columns:
        changes = sorted(
            {
                (str(before), str(after))
                for before, after in zip(data[column], cleaned[column])
                if pd.notna(before) and str(before) != str(after)
            }
        )
        print(f"{column}: standardized {len(changes)} distinct value variant(s)")
        for before, after in changes:
            print(f"  {before!r} -> {after!r}")
        if column in EXPECTED_CATEGORIES:
            observed = set(cleaned[column].dropna().unique())
            unexpected = sorted(observed - EXPECTED_CATEGORIES[column])
            if unexpected:
                print(f"{column}: review unrecognized values {unexpected}")
            else:
                print(f"{column}: values match expected categories")
        else:
            print(f"{column}: whitespace and casing standardized")

    print("\nMISSING VALUES AFTER CLEANING:")
    print(cleaned.isna().sum().to_string())
    print(
        "\nScore validation passed: non-missing scores are numeric and within "
        "the inclusive range 0-100."
    )
    print(
        "Duplicate rows are reported but retained because identical records "
        "may represent different students."
    )
    print("Added column: average score (mean of all three subject scores).")
    return cleaned


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preprocess up to the first 10 rows of a student performance CSV."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=DEFAULT_CSV_PATH,
        help=f"CSV path (default: {DEFAULT_CSV_PATH})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Cleaned CSV output path (default: {DEFAULT_OUTPUT_PATH})",
    )
    args = parser.parse_args()

    source_path = args.csv.resolve()
    output_path = args.output.resolve()
    if source_path == output_path:
        raise ValueError("Output path must differ from the source CSV path.")

    cleaned = preprocess(load_sample(source_path))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)
    print(f"\nSaved cleaned sample ({len(cleaned)} rows) to: {output_path}")


if __name__ == "__main__":
    main()
