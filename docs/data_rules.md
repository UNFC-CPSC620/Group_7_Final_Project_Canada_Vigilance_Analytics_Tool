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
The dashboard's **Data Quality** tab displays these results for the full
prepared dataset. Date, product, and reaction filters change the analytical
cohort. The diagnostic counts continue to describe the full input.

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

## Product and reaction rankings

Filter the validated child rows by the selected reports' `REPORT_ID` values
before passing them to `rank_products` or `rank_reactions` from
`canada_vigilance.analytics.rankings`. Run the two summaries independently.
Each result contains its source label column and `report_count` (distinct
report IDs per label).

Leading and trailing whitespace is stripped. Missing and blank labels are
omitted, and labels with different capitalization remain distinct. Counts
sort from highest to lowest, with ties sorted by label.

Use `create_ranking_chart` from `canada_vigilance.charts` with the result,
its label column, a chart title and the selected `top_n`. The chart explains
why category totals can exceed the number of unique reports and shows a message
when no named terms are available.

The **Products** and **Reactions** ranking tabs each offer a CSV download.
Each CSV contains the visible Top-N terms and their distinct-report counts,
in the same order as the ranking table. It also records the inclusive initial
receipt dates, the product and reaction filters, and the selected Top-N
limit. A blank filter value represents all products or reactions. Downloads
contain only aggregate rows and are unavailable when a ranking has no rows.

## Monthly trends by recorded seriousness

The Monthly Trends tab uses the same selected reports for the overall trend
and the seriousness breakdown. It uses `DATINTRECEIVED` for the calendar month
and `SERIOUSNESS_ENG` for the report classification. The shared loader retains
one version per report, and the cohort selector passes each selected report ID
once.

| Recorded classification | Output group |
| --- | --- |
| Serious | Serious |
| Not Serious | Not Serious |
| Blank, missing or unrecognized | Unknown |

Recognized labels are matched after trimming surrounding whitespace and
ignoring capitalization. Individual seriousness indicators are not used
to infer the classification. Each selected month shows all three groups,
including zero counts. Their sum equals the baseline monthly distinct-report
count. A date or cohort selection with no matches shows the dashboard's
existing empty-results message.
