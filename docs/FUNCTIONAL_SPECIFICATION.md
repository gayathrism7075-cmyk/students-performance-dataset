# Functional Specification

## 1. Purpose

Describe the behavior of the Student Academic Performance Analysis Dashboard prototype. The application summarizes and displays only the first 10 data records from a CSV.

## 2. Users

- Educators and academic coordinators exploring aggregate score patterns.
- Analysts demonstrating a basic CSV-to-dashboard workflow.

The prototype is not intended for high-stakes or individual student decisions.

## 3. Functional requirements

| ID | Requirement | Current behavior |
|---|---|---|
| FR-01 | Read the configured student performance CSV. | The backend reads the first 10 records from `data/raw/StudentsPerformance.csv` by default. |
| FR-02 | Validate and prepare data. | Required subject score columns are checked; categories are trimmed and case-normalized; known parental-education aliases are standardized; invalid or out-of-range non-missing scores stop processing. |
| FR-03 | Report data quality. | Missing values and exact/normalized duplicate counts are printed. Duplicates are retained. |
| FR-04 | Produce descriptive metrics. | Subject and overall-average count, mean, standard deviation, min, quartiles, and max are calculated. The overall average is present only when all three subject scores exist. |
| FR-05 | Compare groups. | Subject and overall means, student counts, and valid score counts are calculated by gender, test-preparation course, and parental education. |
| FR-06 | Visualize the sample. | Generate subject-average bar, per-record subject-profile line, subject-score histogram, Mathematics/Reading scatter, and gender-composition pie charts. |
| FR-07 | Generate observations. | Report highest/lowest subject averages, their difference, a descriptive Mathematics/Reading correlation when calculable, and the most represented gender category. |
| FR-08 | Display the analysis. | The browser dashboard shows four average-score KPI cards, chart images, generated insights, and filterable group comparisons. |
| FR-09 | Handle unavailable data. | The dashboard displays an actionable error when generated JSON is unavailable and does not invent replacement metrics. |
| FR-10 | State sample limitations. | The interface, charts, and generated insight text identify the first-10-record prototype limitation. |
| FR-11 | Produce a final report. | A successful pipeline run writes a Markdown report containing preprocessing checks, analysis tables, chart references, insights, conclusions, and limitations. |

## 4. Dashboard interactions

- **Refresh data:** Fetch the latest generated dashboard JSON and redraw the page.
- **Group by:** Select gender, test-preparation course, or parental level of education.
- **Category:** Optionally filter the selected comparison to one category.
- **Score table:** Display group size and mean Mathematics, Reading, Writing, and overall scores. Missing score values are excluded from means; their valid counts are included in backend results.

## 5. Calculation rules

- Subject means use available numeric scores in the selected sample.
- Per-record overall score is the mean of all three subject scores; if any subject is missing, the overall score is missing.
- Group means are descriptive only. No significance testing, causal inference, prediction, or student-level classification is performed.
- Mathematics/Reading correlation is reported only when there are at least two complete pairs with variation in both scores.
- Any low-score flag or threshold is not implemented because no threshold has been defined.

## 6. User-visible states

- **Loading:** Dashboard data request is in progress.
- **Loaded:** KPIs, chart images, group comparisons, and insight text are populated.
- **Unavailable:** A clear error explains that the CSV should be placed in `data/raw/` and the backend pipeline run.
- **Chart missing:** The affected chart card explains that chart output must be regenerated.

## 7. Constraints

- The backend reads no more than 10 records per invocation.
- The source CSV is not included in the repository.
- A local HTTP server is needed for browser `fetch`; opening the HTML directly as a `file:` URL is not the documented workflow.
- Findings from 10 records are not representative or generalizable.
