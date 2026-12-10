# Business Requirements Document

## 1. Project overview

**Project:** Student Academic Performance Analysis Dashboard  
**Domain:** Education analytics  
**Sub-domain:** Student academic performance and educational insights  
**Project type:** End-to-end data analytics prototype

The project will turn examination marks and student background fields into descriptive summaries and visualizations that can help educators explore possible areas for academic support.

## 2. Business problem and objective

Raw examination scores do not readily show overall performance, differences between groups, or how scores vary alongside test preparation and parental education.

**Objective:** Provide a clear dashboard of student score patterns and relevant group comparisons to support discussion about academic support. The dashboard is descriptive: it does not establish cause and effect, assess individual ability, or prescribe interventions.

## 3. Users and decisions supported

- **Primary users:** Educators, academic coordinators, and institutional analysts.
- **Supported use:** Explore aggregate score patterns and identify questions for further investigation.
- **Not supported:** High-stakes decisions about an individual student, causal claims, or population-wide conclusions from this prototype.

## 4. Initial scope

- Use the first **10 data records** in the input CSV, excluding its header.
- Report Mathematics, Reading, and Writing score summaries.
- Compare descriptive averages across gender groups.
- Explore score patterns by test-preparation status and parental education.
- Show score distributions and highlight low observed scores as prompts for review, not diagnoses.
- Keep the source data in CSV format and build visualizations with Matplotlib and Seaborn.
- A browser-based frontend will use HTML, CSS, and JavaScript; Python, Pandas, and NumPy will support data handling and analysis.
- The frontend will display score KPIs, generated charts, sample insights, and filterable group comparisons from the backend pipeline outputs.

Out of scope for this prototype: predictive modeling, causal analysis, student-level recommendations, user accounts, data ingestion from institutional systems, and generalization to a larger population.

## 5. Business questions

1. What are the average Mathematics, Reading, and Writing scores among the 10 included records?
2. How do observed score averages differ across gender groups?
3. Do the observed scores vary between students with and without a completed test-preparation course?
4. How do observed scores vary across parental education categories?
5. What score ranges and potential low-score areas appear in this small sample?

## 6. Measures and visuals

- **Subject averages:** Mean score for each of the three subjects.
- **Overall average:** Mean of the three subject scores per record, summarized across included records.
- **Group averages:** Subject and overall averages grouped by available demographic or preparation category.
- **Descriptive statistics:** Count, mean, standard deviation, minimum, quartiles, and maximum for each subject and the overall average.
- **Score distributions:** Per-subject distributions, with individual observations visible where practical.
- **Visualizations:** Subject-average bar chart, per-record subject-profile line chart, subject-score histogram, Mathematics/Reading scatter plot, and gender-composition pie chart.
- **Potential support signal:** Low observed marks may be highlighted for educator review. Any threshold must be explicitly defined before implementation; it must not be presented as a validated risk classification.

All summaries must state that they describe at most 10 records. Group comparisons must show group sizes because very small or empty groups make averages unstable or unavailable.

## 7. Dataset contract and assumptions

The expected input is a CSV named `StudentsPerformance.csv`, placed at `data/raw/StudentsPerformance.csv`. No dataset is currently present in the project, so these are assumptions to validate when the file is supplied.

Expected columns from the commonly distributed Student Performance dataset:

| Column | Expected meaning | Expected use |
|---|---|---|
| `gender` | Student gender category | Group comparison |
| `race/ethnicity` | Reported race/ethnicity group | Optional descriptive grouping |
| `parental level of education` | Highest reported parental education category | Group comparison |
| `lunch` | Lunch category | Optional descriptive grouping |
| `test preparation course` | Test-preparation completion status | Group comparison |
| `math score` | Mathematics mark | Score measure |
| `reading score` | Reading mark | Score measure |
| `writing score` | Writing mark | Score measure |

The implementation must check that required columns exist and that subject scores can be interpreted numerically. It must not silently substitute a different dataset or invent missing values.

## 8. Data handling and quality

- Preserve the source CSV unchanged in `data/raw/`.
- Restrict analysis to the first 10 data rows, consistently and explicitly.
- Report missing or invalid values rather than silently treating them as zero.
- Standardize text categories by trimming whitespace and normalizing case; apply only explicit aliases for known spelling variants.
- Validate examination scores as numeric values in the inclusive 0-100 range. Preserve missing scores as missing and report them.
- Report duplicate records without automatically deleting them; identical marks and category values may represent different students.
- Add an overall average only when all three subject scores are present.
- Keep derived files and charts separate from the source data.
- Use only the fields needed for the stated summaries.

## 9. Limitations and responsible interpretation

The 10-record limit is suitable only for demonstrating the workflow and dashboard. Results can change substantially with one observation, group sizes may be tiny, and the sample may not reflect any institution or population. Observed associations do not demonstrate that test preparation or parental education caused a score difference. Group differences must not be interpreted as inherent ability differences.

## 10. Implementation status

The backend pipeline and browser dashboard are implemented for the documented first-10-row workflow. The project does not currently contain the source CSV, so the data pipeline has only been verified with temporary test data; no real student performance findings are available.

| Area | Status |
|---|---|
| CSV loading, cleaning, validation, and first-10-row analysis | Implemented; awaiting the real source CSV |
| Descriptive statistics, group comparisons, and five charts | Implemented; outputs are generated by the backend pipeline |
| Browser KPIs, chart display, group/category filters, and missing-data state | Implemented |
| Results-based Markdown final report | Implemented; generated after a successful pipeline run |
| Low-score highlighting or support classification | Not implemented; requires a defined and reviewed threshold |
| Generalization beyond the first 10 records | Out of scope for this prototype |

## 11. Acceptance criteria for this prototype

- The project setup identifies the required CSV location and expected columns.
- Analysis uses no more than the first 10 data records.
- Dashboard outputs include the three subject averages, group counts for comparisons, and score distributions.
- Analysis outputs include descriptive statistics and gender, test-preparation, and parental-education comparisons with group and valid-score counts.
- A successful pipeline run produces a final report with data-quality checks, sample results, charts, insights, conclusions, and limitations.
- The browser dashboard loads generated backend JSON and charts, shows a clear unavailable-data message when outputs are missing, and provides interactive group/category filters.
- Invalid/missing required data is surfaced clearly.
- Charts and summaries state the sample size and prototype limitation.
- No result is represented as causal, predictive, or generalizable.
