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
Explore prepared Canada Vigilance adverse reaction reports. The dashboard shows
how the selected distinct reports are distributed across age groups and explains
the dataset-wide validation results.

## Team Members
- Oscar
- Roy
- Millicent
- Basil

## Product Vision
Develop an interactive tool that helps users
explore Canada Vigilance reporting patterns.

## Dataset Description
| File | Source rows | Grain |
| --- | ---: | --- |
| `reports.csv` | 151,004 | One row per report, keyed by `REPORT_ID` |
| `report_drugs.csv` | 856,399 | One row per reported drug record, keyed by `REPORT_DRUG_ID` |
| `reactions.csv` | 631,915 | One row per reported reaction record, keyed by `REACTION_ID` |

The prepared subset covers reports initially received in 2024–2025. Both child
tables link to `reports.csv` through `REPORT_ID`. Each report can have multiple
records in each child table. Dashboard filters select matching report IDs
without joining the two child tables to each other. See the [data rules](docs/data_rules.md).

## Project Structure
- `app.py` runs the Streamlit dashboard.
- `canada_vigilance/data_loader.py` loads the files and exposes validation results.
- `canada_vigilance/validation.py` normalizes keys and records key checks.
- `canada_vigilance/processing.py` converts dates and ages for analysis.
- `canada_vigilance/filters.py` selects distinct report cohorts.
- `canada_vigilance/analytics/comparisons.py` groups selected reports by age.
- `data/raw/` holds the three prepared input files locally.
- `tests/`, `docs/`, and `evidence/` hold checks, documentation, and sprint evidence.

## Installation and Setup

### 1. Clone the Repository
```sh
git clone https://github.com/UNFC-CPSC620/Group_7_Final_Project_Canada_Vigilance_Analytics_Tool.git
cd Group_7_Final_Project_Canada_Vigilance_Analytics_Tool
```

### 2. Install Dependencies
Use Python 3.11 or later.

```sh
python -m pip install -r requirements-dev.txt
```

### 3. Add the Datasets
Place `reports.csv`, `report_drugs.csv`, and `reactions.csv` in `data/raw/`.
Set `CANADA_VIGILANCE_DATA` to use a different directory.

### 4. Run the Dashboard
```sh
python -m streamlit run app.py
```

### 5. Run Tests
```sh
python -m pytest -v
```

## Agile Development
- Product Backlog: 12 User Stories
- Sprint 1: Initial functional dashboard
- Sprint 2: Additional analytics and improvements
- TDD: At least 5 User Stories
- Refactoring: At least 2 major activities

## Team Liftoff Charter
See the [Group 7 team liftoff charter](docs/team_charter.md).

## GitHub Project
See [Group 7 Final Project Agile](https://github.com/orgs/UNFC-CPSC620/projects/145)
for the backlog and sprint board.

## Limitations
The dataset contains suspected adverse reaction
reports and cannot establish drug causation.
