# Data Connectivity

## 1. Source

The application reads a local CSV file. The expected default location is:

```text
data/raw/StudentsPerformance.csv
```

The dataset is not included in this project. The user must place an authorized copy at the expected path or provide another path using the pipeline's `--csv` argument.

## 2. CSV format and schema

- Comma-separated values with a header row.
- Column names are case-sensitive and must match the names below.
- The backend uses Pandas `read_csv` with `nrows=10`; the header is not counted as a record.

| Column | Required by full pipeline | Expected value |
|---|---:|---|
| `gender` | Yes | Category, commonly `female` or `male` |
| `race/ethnicity` | No | Optional category, commonly `group A` through `group E` |
| `parental level of education` | Yes | Category such as `some college` or `bachelor's degree` |
| `lunch` | No | Optional category, commonly `standard` or `free/reduced` |
| `test preparation course` | Yes | Category, commonly `completed` or `none` |
| `math score` | Yes | Numeric score from 0 to 100 |
| `reading score` | Yes | Numeric score from 0 to 100 |
| `writing score` | Yes | Numeric score from 0 to 100 |

The three score columns are required during CSV loading. Gender, test-preparation course, and parental education are additionally required by the complete analysis pipeline. Optional columns are retained but are not used in current comparisons.

## 3. Validation and normalization

- The source CSV is read without modifying it.
- Subject scores are converted to numeric values. Non-numeric non-missing values and values outside the inclusive 0-100 range raise an error.
- Missing scores remain missing, are reported during preprocessing, and are excluded from that subject's statistics.
- The overall score is missing if any of the three subject scores is missing.
- Text categories are whitespace-trimmed and normalized to lowercase. Known parental education spelling variants are mapped to canonical labels.
- Unrecognized category values are reported for review; they are not guessed or fuzzy-corrected.
- Duplicate records are reported but retained.

## 4. Generated data interfaces

### Cleaned sample

```text
data/processed/student_performance_first10_cleaned.csv
```

The cleaned CSV contains at most 10 records, the original columns after standardization, numeric subject scores, and an `average score` column.

### Dashboard JSON

```text
outputs/reports/dashboard_data.json
```

Top-level fields:

- `recordCount`: number of included records.
- `scopeNotice`: user-facing sample limitation.
- `kpis`: labels, score means, and valid score counts.
- `groupComparisons`: group category, student count, valid score counts, and means.
- `insights`: generated descriptive statements.
- `charts`: chart titles, image filenames, and accessible descriptions.

The browser fetches this file from the same local project server. It fetches chart images from `outputs/figures/`.

### Other outputs

- `outputs/reports/descriptive_statistics_first10.csv`
- `outputs/reports/group_comparisons_first10.csv`
- `outputs/reports/visualization_insights_first10.txt`
- `outputs/reports/final_report.md`
- PNG chart files in `outputs/figures/`

Generated files and raw CSVs are ignored by Git; do not treat output files as source-of-truth data.

## 5. Connectivity errors

- **Missing CSV:** Backend raises a `FileNotFoundError` with the expected location and `--csv` guidance.
- **Empty CSV:** Backend raises a `ValueError`.
- **Missing required columns:** Backend raises a `ValueError` listing the missing columns.
- **Invalid scores:** Backend raises a `ValueError` identifying the CSV row, column, and invalid value.
- **Missing dashboard JSON:** The frontend displays an error and instructions to run the pipeline.
- **Missing chart image:** The corresponding frontend chart card shows a regeneration message.
