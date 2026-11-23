# Canada Vigilance data foundation

## Load the prepared data

Copy the supplied `reports.csv`, `report_drugs.csv`, and `reactions.csv` to
`data/raw/`. From the repository root, use Python 3.11 or later and install the
development dependencies with `python -m pip install -r requirements-dev.txt`.

```python
from canada_vigilance.data_loader import load_all_data

data = load_all_data()
reports = data.reports
drugs = data.drugs
reactions = data.reactions
diagnostics = data.diagnostics
```

Use `load_all_data()` when an analysis needs several tables. It reads each
file once. Use `load_reports()`, `load_drugs()`, or `load_reactions()` when
you only need one prepared DataFrame. The child loaders also read the report
table to verify their links. All four functions accept a directory as a
`pathlib.Path` if your files are stored elsewhere. The existing `load_data(path)`
entry point returns the same object as `load_all_data(path)`.

Missing or unreadable files, missing required columns, and input files with no
data rows raise `DataError` with the filename. Each `ValidationCount` in
`data.diagnostics` has a dataset, check, count, unit, and handling rule.
Dashboard pages can display these results with
`canada_vigilance.diagnostics.show_diagnostics(data.diagnostics)`. Pass the
loader's original diagnostics even when the page filters the report table.

## Tables and fields

| File | Required columns | Additional analysis fields kept when present |
| --- | --- | --- |
| `reports.csv` | `REPORT_ID`, `VERSION_NO`, `DATINTRECEIVED`, `SERIOUSNESS_ENG`, `GENDER_ENG`, `AGE`, `AGE_Y`, `AGE_UNIT_ENG` | `REPORT_NO`, `OUTCOME_ENG` |
| `report_drugs.csv` | `REPORT_DRUG_ID`, `REPORT_ID`, `DRUGNAME` | `DRUGINVOLV_ENG` |
| `reactions.csv` | `REACTION_ID`, `REPORT_ID`, `PT_NAME_ENG` | `SOC_NAME_ENG` |

- The loader canonicalizes the shared `REPORT_ID` as whole-number text across all three files. Missing or malformed keys are counted and excluded. Identifiers such as `REPORT_NO` stay as text with any leading zeros.
- The report table keeps one row per `REPORT_ID`. Highest numeric version wins regardless of receipt date. Blank or unparseable versions rank below numeric versions. Ties retain the first source row.
- Child records must reference a retained report. Unmatched links and repeated child primary keys are counted. Separate drug or reaction keys can refer to the same report. Use distinct `REPORT_ID` values for report-level counts.
- Missing non-key fields do not remove reports. Missing gender and seriousness become Unknown. Missing product or reaction terms preserve their links and are omitted from named-term filters.
- Missing or invalid dates are flagged. Keep these records in the general population and exclude them from date-limited analyses. The prepared dates use `DD-MON-YY`. The loader also accepts ISO dates.
- A valid `AGE_Y` takes priority. Otherwise, years, months, weeks, days, and hours can be converted from `AGE`. Unknown or unsupported units are flagged when no usable `AGE_Y` is present.
- Source-row exclusions are counted at the stage where they occur. Attribute flags count retained distinct reports and can overlap.

## Prepared-file verification

The supplied files retained 151,004 distinct reports, 856,399 drug rows, and
631,915 reaction rows. All retained child rows matched a report. Missing or
invalid keys, repeated primary keys, unmatched child rows, and missing or
invalid initial receipt dates all had zero counts.

| Flag | Count | Unit |
| --- | ---: | --- |
| Unknown age group | 21,518 | Distinct reports |
| Missing seriousness | 18,949 | Distinct reports |
| Missing gender | 7,295 | Distinct reports |
| Missing product name | 2 | Source rows |
| Missing reaction term | 17 | Source rows |
