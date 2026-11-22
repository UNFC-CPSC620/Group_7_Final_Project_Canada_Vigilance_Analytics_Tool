# Prepared data rules

The course data dictionary defines the file grain and the meanings of
`AGE_Y`, `AGE`, `AGE_UNIT_ENG`, and the date fields.

## Validation and coverage

| File | Required columns |
| --- | --- |
| `reports.csv` | `REPORT_ID`, `VERSION_NO`, `DATINTRECEIVED`, `SERIOUSNESS_ENG`, `GENDER_ENG`, `AGE`, `AGE_Y`, `AGE_UNIT_ENG` |
| `report_drugs.csv` | `REPORT_DRUG_ID`, `REPORT_ID`, `DRUGNAME` |
| `reactions.csv` | `REACTION_ID`, `REPORT_ID`, `PT_NAME_ENG` |

- The loader trims key values and canonicalizes whole-number IDs as text. Zero padding and a decimal suffix containing only zeros have no effect on the ID. Missing and malformed keys are excluded and counted.
- A report ID contributes at most one report. The loader ranks duplicate rows by the numeric value of `VERSION_NO`, regardless of the receipt date. Blank or unparseable version values rank below all numeric versions, including version zero. Ties and groups with no numeric version keep the first source row. The selected row supplies the receipt date. Its version is kept as trimmed text, with blanks stored as missing.
- Child rows must match a retained report. Missing or invalid child keys and orphan rows are excluded before checking duplicate child keys. The first eligible row for each child key is retained. Different child keys may link to the same report.
- A blank product or reaction name preserves the relationship and is omitted from the corresponding named-term filter. Missing seriousness and gender are labeled Unknown.
- Initial received dates accept the prepared `DD-MON-YY` format and ISO dates. Missing and invalid dates are flagged. The reports remain in the general population and are omitted when a year range applies.
- The diagnostics panel uses counts emitted by the loader before dashboard filters. Row exclusions are counted at the stage where they occur. Report attribute flags count retained distinct reports and can overlap.

## Age groups

Use a finite, non-negative `AGE_Y` when supplied. Otherwise, use a finite,
non-negative `AGE` with a supported unit. Years are used directly. Months are
divided by 12. Weeks, days, and hours are converted using 365.25 days per year.
An age of zero is valid. The dictionary does not define how to interpret
`Decade` as an exact age. Reports with that unit and no usable `AGE_Y` appear
in Unknown, along with missing, invalid, or otherwise unsupported values.

The dashboard uses project-defined age bands with lower-inclusive boundaries.

| Label | Age in years |
| --- | --- |
| 0–17 | 0 to less than 18 |
| 18–44 | 18 to less than 45 |
| 45–64 | 45 to less than 65 |
| 65+ | 65 or older |
| Unknown | No usable converted age |

Each selected report falls into one group. The age counts add up to the
selected distinct-report total after year, seriousness, product, or reaction
filters. Selections within a filter match any selected value. Separate filters
apply together.

## Verification on the supplied files

The prepared files retained 151,004 reports, 856,399 drug records, and
631,915 reaction records. There were zero missing or invalid keys, duplicate
primary keys, unmatched child rows, and missing or invalid initial received
dates. Initial received dates spanned 2024-01-01 through 2025-12-31.

| Flag | Count | Unit |
| --- | ---: | --- |
| Unknown age group | 21,518 | Distinct reports |
| Missing seriousness | 18,949 | Distinct reports |
| Missing gender | 7,295 | Distinct reports |
| Missing product name | 2 | Source rows |
| Missing reaction term | 17 | Source rows |

The unfiltered age counts were 5,574 (0–17), 39,482 (18–44), 37,279 (45–64),
47,151 (65+), and 21,518 (Unknown). They reconcile to 151,004 reports.
