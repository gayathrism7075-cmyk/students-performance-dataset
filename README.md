# Student Academic Performance Analysis Dashboard

An education analytics prototype for exploring student Mathematics, Reading, and Writing scores.

## Prototype scope

- Analyze only the first 10 data rows (after the CSV header).
- Use the commonly distributed Student Performance dataset schema described in [the BRD](docs/BRD.md).
- Treat findings as illustrative only; 10 records are not representative of a student population.
- Do not infer causes or make decisions about individual students from these descriptive results.

## Project setup

Requirements: Python 3.12 or later and a browser. The current VS Code workspace is configured to use `venv`.

In PowerShell, activate the existing environment and install the project dependencies:

```powershell
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Place the source CSV at `data/raw/StudentsPerformance.csv`. The dataset is not included in this project; obtain it from an authorized source. The browser dashboard is implemented in `src/frontend/`.

Run the first-10-row exploration after placing the CSV:

```powershell
python src\backend\explore_data.py
```

To explore a CSV at another location, pass `--csv "C:\path\to\StudentsPerformance.csv"`.

Preprocess the first 10 rows, validate the score fields, and save the cleaned sample:

```powershell
python src\backend\preprocess_data.py
```

The script writes `data/processed/student_performance_first10_cleaned.csv`. It reports missing values and duplicate rows but retains duplicates, since identical records may belong to different students. Use `--csv` and `--output` to set alternate paths.

Run descriptive statistics and subject/group score comparisons on the cleaned sample:

```powershell
python -m src.backend.analyze_data
```

This writes `descriptive_statistics_first10.csv` and `group_comparisons_first10.csv` under `outputs/reports/`. The group table includes category sizes and valid score counts alongside means.

Generate the requested charts and sample-limited insights:

```powershell
python -m src.backend.visualize_data
```

This creates subject-average bar, per-record subject-profile line, subject-score histogram, Mathematics/Reading scatter, and gender-composition pie charts under `outputs/figures/`; generated insights are saved under `outputs/reports/`.

Run the complete raw-CSV-to-outputs backend flow in one command:

```powershell
python -m src.backend.pipeline
```

The pipeline uses the first 10 source rows, then writes the cleaned CSV, analysis tables, five charts, insight text, frontend data JSON, and a results-based final report. Override paths with `--csv`, `--processed-output`, `--reports-dir`, and `--figures-dir`.

## Dashboard

After running the pipeline, serve the project root so the browser can fetch the generated reports and chart images:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000/src/frontend/`. The dashboard displays score KPIs, chart images, sample insights, and filterable group comparisons. If the pipeline has not run or the CSV is missing, the page displays the specific data-loading error instead of sample or placeholder metrics.

## Project structure

```text
data/
  raw/                 Source CSV (not committed)
  processed/           Derived data
docs/
  BRD.md               Business requirements and dataset assumptions
notebooks/             Exploratory analysis
outputs/
  figures/             Generated visualizations
  reports/             Generated reports
src/
  backend/             Python analysis
  frontend/            HTML, CSS, and JavaScript dashboard
```

See [docs/BRD.md](docs/BRD.md) for the business questions, measures, assumptions, and limitations.

## Documentation

- [Business Requirements Document](docs/BRD.md)
- [Functional Specification](docs/FUNCTIONAL_SPECIFICATION.md)
- [Data Connectivity](docs/DATA_CONNECTIVITY.md)
- [Data Flow](docs/DATA_FLOW.md)
- [Technical Documentation](docs/TECHNICAL_DOCUMENTATION.md)
- [Final Project Report](docs/FINAL_REPORT.md)
