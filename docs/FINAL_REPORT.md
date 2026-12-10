# Final Project Report

**Project:** Student Academic Performance Analysis Dashboard  
**Report status:** Prototype implementation complete; real-data findings pending  
**Date:** 10 December 2026

## 1. Business problem statement

Raw examination marks do not readily show overall achievement, subject-level patterns, or descriptive differences between student groups. This project implements a dashboard workflow for Mathematics, Reading, and Writing scores, with comparisons by gender, test-preparation course, and parental education.

The business objective is to make a small sample easier to explore and to prompt questions for further review. The dashboard is descriptive and is not designed to assess individual students or establish causes.

## 2. Dataset and scope

The expected source is the Student Performance CSV at `data/raw/StudentsPerformance.csv`. **That CSV is not present in the project**, so no real student records have been analyzed and no real-data findings can be reported.

The current prototype is restricted to the first 10 data records after the header. Its results cannot be generalized to an institution or student population.

## 3. Data preprocessing summary

The backend preprocessing workflow is implemented. When the source file is supplied, it:

- Reads at most the first 10 records and preserves the source CSV.
- Reports missing values and exact/normalized duplicate counts; duplicate records are retained.
- Trims category whitespace, normalizes category casing, and applies explicit known parental-education aliases.
- Validates non-missing subject scores as numeric values from 0 to 100.
- Leaves missing scores missing and creates an overall average only when all three subject scores are present.
- Writes the cleaned sample to `data/processed/student_performance_first10_cleaned.csv`.

These checks have not yet been applied to real student records because the source CSV is unavailable.

## 4. Analysis results

**No real-data statistics or group comparisons are available yet.** The pipeline will calculate count, mean, standard deviation, minimum, quartiles, and maximum for each subject and the overall average. It will also calculate mean scores and group sizes for gender, test-preparation status, and parental education.

| Result | Current status |
|---|---|
| Mathematics, Reading, and Writing averages | Not calculated; source CSV missing |
| Overall average | Not calculated; source CSV missing |
| Gender comparison | Not calculated; source CSV missing |
| Test-preparation comparison | Not calculated; source CSV missing |
| Parental-education comparison | Not calculated; source CSV missing |

Temporary synthetic data used for software checks is not project data and is intentionally excluded from these findings.

## 5. Charts and visual insights

The dashboard pipeline is configured to create:

1. Subject-average bar chart.
2. Per-record subject-profile line chart.
3. Subject-score histogram.
4. Mathematics-versus-Reading scatter plot.
5. Gender-composition pie chart.

The charts and generated insights have been verified with temporary test data, but **no charts or visual findings based on real student data are available**. On a successful run with the actual CSV, the pipeline writes PNGs to `outputs/figures/`, insights to `outputs/reports/visualization_insights_first10.txt`, and dashboard data to `outputs/reports/dashboard_data.json`.

## 6. Conclusion and recommendations

The planned data flow, preprocessing, descriptive analysis, visualizations, and browser dashboard are implemented. The project is ready for real-data execution, but its analytical objective is not complete until an authorized source CSV is provided.

Recommendations:

1. Obtain the intended dataset from an authorized source and verify its column headers before processing.
2. Run `python -m src.backend.pipeline` and review its preprocessing checks, output tables, charts, and generated `outputs/reports/final_report.md`.
3. Treat any observed group differences as descriptive rather than causal, especially with very small group sizes.
4. Do not make individual academic decisions from this prototype. If a low-score flag is later requested, define and review its threshold with educators before implementation.
5. Use a larger, appropriately sourced dataset for any institutional conclusions; change the 10-row prototype limit only as a separate, approved scope decision.

## 7. Limitations

- The required source CSV is missing; all real-data result sections are therefore unavailable.
- Ten records are a prototype sample and may not represent a larger population.
- Small groups and missing scores can make means unstable.
- The analysis does not test causality, predict outcomes, or define a validated academic-support threshold.
