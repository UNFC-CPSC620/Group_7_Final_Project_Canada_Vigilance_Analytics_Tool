# US-07 seriousness trend verification

## Test-first evidence

- The reconciliation fixture failed at `47133dc` because
  `DashboardData` had no seriousness breakdown.
- After implementation, the local pytest run passed all 54 tests. The US-07
  fixture covers duplicate report IDs and child rows, conflicting duplicate
  labels, unknown values, inclusive date boundaries, a zero-count month and
  baseline, filtered and empty cohorts.
- To rerun the fixture, use `python -m pytest -q tests/test_us07_seriousness.py`.
  To run the regression tests, use `python -m pytest -q`.

## Dashboard verification

The app was exercised with Streamlit AppTest and the three supplied CSVs.

| Selection | Months | Serious | Not Serious | Unknown | Baseline reports |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full date range, all products and reactions | 24 | 102,372 | 29,683 | 18,949 | 151,004 |
| February 2024, REMDANTRY and Drug ineffective | 1 | 7 | 3 | 0 | 10 |

The sum of the three groups matched the existing trend in each displayed
month. With US-06 integrated, selecting a product absent from February 2024
shows the no-matching-reports warning and zero monthly counts. The separate
Product Cohort Comparison tab remains available.

To reproduce in VS Code, install `requirements-dev.txt`, place the supplied
CSVs under `data/raw/` with their standard filenames, then run
`python -m streamlit run app.py` in the integrated terminal. Use the listed
filters and compare **View Monthly Counts by Seriousness** with
**View Monthly Data** in the **Monthly Trends** tab.
