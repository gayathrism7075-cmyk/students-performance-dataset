# Data Flow

## 1. End-to-end flow

```text
data/raw/StudentsPerformance.csv
             |
             v
load_sample() -- Pandas reads header + at most 10 records
             |
             v
preprocess() -- missingness/duplicates, category normalization,
             |  score validation, average score
             v
data/processed/student_performance_first10_cleaned.csv
             |
       +-----+------+
       |            |
       v            v
analyze()       create_charts()
       |            |
       |            +--> outputs/figures/*.png
       v
group comparisons + descriptive statistics
       |
       +--> outputs/reports/*.csv
       +--> visualization_insights_first10.txt
       +--> dashboard_data.json
       +--> final_report.md
                      |
                      v
             src/frontend/app.js
                      |
                      v
       KPI cards, charts, filters, insights
```

## 2. Pipeline sequence

The recommended single-command entry point is:

```powershell
python -m src.backend.pipeline
```

1. Resolve the source and output paths.
2. Read at most the first 10 CSV records.
3. Standardize text categories and validate subject scores.
4. Report missing values and duplicate counts; retain duplicate records.
5. Add an overall average only when all three subject scores are present.
6. Calculate descriptive statistics and group comparisons.
7. Generate charts and descriptive insights.
8. Write the cleaned CSV, report files, and `dashboard_data.json`.
9. The frontend fetches dashboard JSON and chart images from the local static server.

The pipeline surfaces exceptions to the caller; it does not silently substitute sample data or suppress invalid-score errors.

## 3. Main transformations

| Stage | Input | Transformation | Output |
|---|---|---|---|
| Load | Raw CSV | Read header and first 10 data rows | In-memory DataFrame |
| Clean | In-memory DataFrame | Normalize text, validate score type/range, check missingness and duplicates | Cleaned DataFrame |
| Derive | Cleaned DataFrame | Row mean of Mathematics, Reading, and Writing only when all exist | `average score` |
| Analyze | Cleaned DataFrame | Descriptive statistics and group counts/means | Summary and comparison DataFrames |
| Visualize | Cleaned DataFrame | Five charts and sample-limited narrative insights | PNGs and insight text |
| Publish | Summary objects | Serialize browser payload | `dashboard_data.json` |
| Display | JSON and PNG outputs | Populate KPIs, chart cards, insight list, and comparison filters | Browser dashboard |

## 4. Data boundaries

- The raw CSV remains unchanged.
- Only the first 10 data records enter the pipeline.
- The dashboard is a read-only consumer of generated JSON and images.
- The browser does not connect directly to the raw CSV.
- Generated test or analytical outputs are not a replacement for the source dataset.
