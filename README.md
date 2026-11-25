# Group_7_Final_Project_Canada_Vigilance_Analytics_Tool
Activity for CPSC620 Agile Software Development Course at UNFC

## Team Liftoff Charter

The following charter defines our team's shared vision,
mission, priorities, working agreements, and expectations
for the Canada Vigilance Adverse Reaction Analytics Tool.

| Charter Item | Team Agreement |
|---|---|
| **Stakeholders** | Safety analysts need correctly counted, explorable reporting patterns. The instructor requires reproducibility and Agile evidence. Developers need clear module boundaries and peer review. |
| **Product Vision** | Develop an interactive tool that helps users explore Canada Vigilance reporting patterns. |
| **Team Mission** | Deliver a working, tested application through two Agile sprints. |
| **Success Criteria** | 1. Fixture tests verify distinct-report counts after filtering.<br>2. A teammate can start the application and run tests from a fresh clone using the prepared CSV files.<br>3. An analyst can answer a time-trend question and a cohort comparison question using the dashboard. |
| **Success Sliders** | **Priority scale (1–5):** Accuracy and Quality = 5; Delivery Date = 5; Analytical Scope = 3; UI Polish = 3. Optional features will be reduced first if capacity changes. |
| **Working Agreements** | Each member shares daily updates about completed work, next tasks, and blockers. Blockers and important decisions are documented in GitHub Issues. Pull requests should be reviewed by another team member within one working day whenever possible. Unresolved decisions are discussed during team check-ins. |
| **Definition of Done (DoD)** | Acceptance criteria are verified; appropriate tests pass; peer review is completed and feedback addressed; the pull request is merged; relevant documentation is updated; and the GitHub Issue and Project board are updated. TDD and refactoring evidence is recorded when applicable. |
| **Collaboration Schedule** | Sprint Planning takes place at the beginning of each sprint. Team members maintain communication through WhatsApp throughout the day. A daily standup meeting time will be agreed upon for the duration of both sprints. |
| **Communication Channels** | **WhatsApp:** Daily communication, coordination, and meeting arrangements.<br>**GitHub:** Source code, branches, pull requests, peer reviews, and documentation.<br>**GitHub Projects:** Product Backlog, sprint planning, task assignments, and progress tracking. |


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
changes in reporting volumes over time based on the initial
receipt date of each report.

### Analytical Methodology

- Uses `DATINTRECEIVED` as the initial receipt date.
- Counts distinct `REPORT_ID` values per calendar month.
- Prevents multiple associated drug or reaction records from
  inflating monthly report counts.
- Includes both boundaries of the selected date window.
- Excludes invalid or missing receipt dates from time-series analysis.
- Excludes records with missing report identifiers.
- Includes months without reports with a count of zero.
- Returns results in chronological order.
- Supports partial-month date selections.
- Rejects reversed date windows.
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
| Monthly summary unit tests passed | 10/10 |
| Full regression tests passed at validation | 20/20 |

Reporting volumes describe submitted reports and should not
be interpreted directly as adverse reaction incidence or
medication safety risk.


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

## Team Liftoff Charter
Link to docs/team_charter.md.

## GitHub Project
Add your GitHub Project URL.

## Limitations
The dataset contains suspected adverse reaction
reports and cannot establish drug causation.



## Monthly Unique Report Summary

The monthly report summary enables safety analysts to
identify changes in adverse reaction reporting volumes
over time.

### Analytical Methodology

- Uses DATINTRECEIVED as the initial receipt date.
- Counts distinct REPORT_ID values for each calendar month.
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

monthly_report_summary(reports, start_date, end_date)

The function expects prepared report data from the
data-loading and validation module.

### Output Contract

| Column | Data type | Description |
|---|---|---|
| month | datetime | First calendar day of the reporting month |
| unique_reports | integer | Number of distinct reports received |

### Validation Results

The function was validated using the prepared Canada
Vigilance dataset covering January 2024 to December 2025.

- Total distinct source reports: 151,004
- Total aggregated monthly reports: 151,004
- Number of calendar months: 24
- Reconciliation difference: 0
- Monthly summary unit tests: 10 passed
- Full regression test suite: 20 passed

### Analytical Limitation

Reporting volumes represent submitted reports and should
not be interpreted directly as adverse reaction incidence,
causality, or medication safety risk.
