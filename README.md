# Group_7_Final_Project_Canada_Vigilance_Analytics_Tool
Activity for CPSC620 Agile Software Development Course at UNFC

## Team Liftoff Charter

[View the Team Liftoff Charter](docs/team_charter.md)|


# Canada Vigilance Adverse Reaction Analytics Tool

## Project Overview
Brief description of the project and objectives.

## Team Members
- Oscar
- Roy
- Millicent
- Basil

## Product Vision
Develop an interactive tool that helps users
explore Canada Vigilance reporting patterns.

## Dataset Description
The prepared data contains one row per report in `reports.csv`. The
`report_drugs.csv` and `reactions.csv` files can each contain several rows
for a single `REPORT_ID`. Use the [data foundation guide](docs/data_rules.md)
for the shared loader, validation rules, and full-data verification results.

## Monthly Unique Report Summary

The monthly report summary enables safety analysts to identify
changes in adverse reaction reporting volumes over time based
on the initial receipt date of each report.

### Analytical Methodology

- Expects prepared report data with `DATINTRECEIVED` already
  parsed into a datetime data type by the shared data loader.
- Raw date strings with mixed formats must be standardized
  by the shared loader before monthly aggregation.
- Uses `DATINTRECEIVED` as the initial receipt date.
- Counts distinct `REPORT_ID` values for each calendar month.
- Prevents multiple associated drug or reaction records
  from inflating report counts within a month.
- Includes both the start and end dates of the selected
  reporting window.
- Excludes invalid or missing receipt dates from the
  time-series analysis.
- Excludes records with missing report identifiers.
- Includes months without reports with a count of zero.
- Returns results in chronological order.
- Preserves the original input DataFrame.

### Function Interface

The reusable function is implemented in
`canada_vigilance/analytics/trends.py`.

```python
from canada_vigilance.analytics.trends import monthly_report_summary

monthly_summary = monthly_report_summary(
    reports,
    start_date="2024-01-01",
    end_date="2025-12-31"
)
```

The function expects prepared report data from the shared
data-loading and validation module.

### Chart Output Contract

| Column | Data Type | Description |
|---|---|---|
| `month` | Datetime | First calendar day of the reporting month |
| `unique_reports` | Integer | Number of distinct reports received |

The trend visualization uses `month` as the X-axis and
`unique_reports` as the Y-axis.

### Validation Results

The function was validated against the prepared Canada Vigilance
dataset covering January 2024 to December 2025.

| Validation Metric | Result |
|---|---:|
| Calendar months | 24 |
| Original distinct reports | 151,004 |
| Aggregated monthly reports | 151,004 |
| Reconciliation difference | 0 |
| Monthly summary unit tests passed | 23/23 |
| Full regression tests passed | 33/33 |

Reporting volumes describe submitted reports and should not
be interpreted directly as adverse reaction incidence,
causality, or medication safety risk.

## Product Cohort Comparison

The product cohort comparison enables safety analysts to compare reported reaction patterns across two selected products using a common initial receipt date range and independent cohort denominators.

The functionality supports distinct report counts, reaction-level percentages, overlapping cohorts, empty-cohort handling and configurable Top-N reaction comparisons.

For detailed analytical methodology, function specifications, acceptance criteria, testing and validation results, see the [Product Cohort Comparison Documentation](docs/us06_product_cohort_comparison.md).

## Project Structure
The `canada_vigilance/` package contains the shared loader, validation, and
processing code. Fixture tests are in `tests/`. The three prepared CSVs
belong in `data/raw/`.

## Installation and Setup

### 1. Clone the Repository
git clone <repository-url>

### 2. Install Dependencies
python -m pip install -r requirements-dev.txt

### 3. Add the Datasets
Copy the supplied `reports.csv`, `report_drugs.csv`, and `reactions.csv` into
`data/raw/`. The repository does not include the prepared CSVs.

### 4. Run the Dashboard
python -m streamlit run app.py

### 5. Run Tests
python -m pytest -v

## Agile Development
- Product Backlog: 12 User Stories
- Sprint 1: Initial functional dashboard
- Sprint 2: Additional analytics and improvements
- TDD: At least 5 User Stories
- Refactoring: At least 2 major activities

## GitHub Project
(https://github.com/UNFC-CPSC620/Group_7_Final_Project_Canada_Vigilance_Analytics_Tool/pull/26)

## Limitations
The dataset contains suspected adverse reaction
reports and cannot be interpreted directly as adverse reaction incidence,
causality, or medication safety risk.
