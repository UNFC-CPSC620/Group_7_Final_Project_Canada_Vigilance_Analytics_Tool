# RF-01 Data validation refactor

The US-08 loader defined schema checks, report deduplication, and orphan
handling alongside the CSV reads. RF-01 places the schema and relationship
rules in `canada_vigilance/validation.py`. The loader coordinates reading,
normalization, and the existing date and age transformations. Single-table
and combined loading now use the same drug and reaction configuration.

All 12 fixture and dashboard tests passed both at the US-08 baseline
(`58c3680`) and after this refactor. For the three prepared CSVs, table
column order, row counts, ordered row contents, and every diagnostic's
name, value, unit, and treatment matched the baseline.
