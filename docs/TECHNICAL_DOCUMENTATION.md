# Technical Documentation

## 1. Architecture

- **Backend:** Python 3.12+, Pandas, NumPy, Matplotlib, and Seaborn.
- **Frontend:** Static HTML, CSS, and JavaScript.
- **Storage:** Local CSV input, generated CSV/JSON reports, and PNG charts.
- **Serving:** Python's built-in HTTP server for local browser access.

No database, external API, authentication, or application server is used.

## 2. Repository map

```text
src/
  backend/
    explore_data.py       Inspect the first 10 CSV rows
    preprocess_data.py    CSV loader, normalization, validation, cleaned output
    analyze_data.py       Descriptive statistics and group comparisons
    visualize_data.py     Five plots and generated sample insights
    reporting.py          Results-based Markdown final report
    pipeline.py           End-to-end orchestration and dashboard JSON
  frontend/
    index.html            Dashboard structure
    styles.css            Responsive presentation
    app.js                Fetching, KPI rendering, charts, and group filters
data/
  raw/                    Source CSV supplied by the user
  processed/              Cleaned first-10-row CSV
outputs/
  figures/                Generated PNG files
  reports/                CSV, TXT, and JSON analysis outputs
docs/                     Project and technical documentation
```

## 3. Backend modules

### `preprocess_data.py`

- `load_sample(path)`: load the first 10 rows and verify the three score columns.
- `standardize_categories(data)`: normalize text casing and whitespace and apply known aliases.
- `validate_scores(data)`: convert score columns to numeric and reject invalid or out-of-range non-missing values.
- `preprocess(data)`: report data quality, standardize data, add the overall average, and return a cleaned DataFrame.
- CLI output: `data/processed/student_performance_first10_cleaned.csv`.

### `analyze_data.py`

- `analyze(data)`: return descriptive statistics and group comparisons for gender, test preparation, and parental education.
- Standalone CLI reads the cleaned CSV and writes the two analysis CSV reports.

### `visualize_data.py`

- `create_charts(data, figures_dir)`: save the subject-average bar chart, record-profile line chart, subject histogram, Mathematics/Reading scatter plot, and gender-composition pie chart.
- `generate_insights(data)`: return a list of sample-limited descriptive observations.

### `pipeline.py`

- `run_pipeline(...)`: orchestrate loading, preprocessing, analysis, visualization, and report serialization.
- `PipelineResult`: returns the sample size and output paths.
- CLI is the recommended complete backend entry point.
- Writes `outputs/reports/final_report.md` with the run's preprocessing summary, statistics, group comparisons, chart paths, insights, conclusions, and limitations.

## 4. Frontend behavior

The frontend requests `../../outputs/reports/dashboard_data.json` and loads image files listed in the JSON from `../../outputs/figures/`. It uses DOM text nodes for generated values, offers dimension/category selectors, and provides a refresh button. On missing or malformed data it clears the displayed metrics and reports an actionable error.

Because browser `fetch` is used, serve the repository root over HTTP rather than opening `index.html` directly.

## 5. Setup and run

From the project root in PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Place the source dataset at `data/raw/StudentsPerformance.csv`, then run:

```powershell
python -m src.backend.pipeline
```

To select another source:

```powershell
python -m src.backend.pipeline --csv "C:\path\to\StudentsPerformance.csv"
```

Other supported pipeline options are `--processed-output`, `--reports-dir`, and `--figures-dir`.

Serve the frontend locally:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000/src/frontend/`.

## 6. Re-running and generated files

Each successful run replaces the generated outputs at the chosen paths. The original source CSV is not modified. The default generated files are excluded from Git using `.gitignore`.

## 7. Limitations

- No real source CSV is currently checked into the project. Real dashboard numbers cannot be produced until one is supplied.
- The first-10-row scope is a prototype constraint, not a statistically representative sample.
- Category comparisons and correlations are descriptive only.
- No score threshold, warning classification, causal analysis, or predictive feature is implemented.
- The static HTTP server is for local development and does not provide production security, authentication, or access control.

## 8. Troubleshooting

| Symptom | Resolution |
|---|---|
| `Dataset not found` | Place the CSV at the default path or pass `--csv`. |
| Missing score or comparison columns | Verify exact header spellings in the CSV against [Data Connectivity](DATA_CONNECTIVITY.md). |
| Invalid examination score | Correct the named row and column; valid scores must be numeric and from 0 through 100. |
| Dashboard reports a 404 for JSON | Run the pipeline successfully, then reload the browser page. |
| Chart cards show missing images | Rerun the pipeline with the default reports/figures directories. |
| Browser page cannot be opened | Confirm the HTTP server is running from the project root and use the documented URL. |
