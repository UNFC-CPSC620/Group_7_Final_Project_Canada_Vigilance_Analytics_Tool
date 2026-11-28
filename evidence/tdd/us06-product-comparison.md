# US-06 product cohort comparison test evidence

- Red (`757fcd4`): All eight initial comparison tests failed against the unimplemented analytical function.
- Green (`2a1985f`): All eight comparison tests passed after implementing the product cohort comparison function. The full regression suite passed 61 tests.
- Extended tests (`78f9f1f`): Added edge-case tests for empty cohorts, input preservation, consistent output columns and reversed date ranges. All 14 comparison tests and 67 regression tests passed.
- Refactor (`8fc0814`): Extracted reusable cohort selection and percentage calculation helpers. All 14 comparison tests and 67 regression tests continued to pass.
- Dashboard Red (`77de92e`): Defined eight dashboard preparation tests before implementing the display preparation function.
- Dashboard Green (`7b5286c`): All eight dashboard preparation tests passed.
- Dashboard integration (`abfe150`): Integrated the product cohort comparison into the interactive dashboard.

The completed automated test suite passed all 75 tests, including 14 comparison tests and eight dashboard preparation tests.

The analytical fixtures cover distinct report counting, different cohort denominators, overlapping reports, duplicate child records, empty cohorts, absent reaction terms, inclusive date boundaries and input data preservation.

Dashboard preparation fixtures verify Top-N selection, reaction prioritization, percentage preservation, empty results and invalid display parameters.

Run the focused tests with:

```bash
python -m pytest tests/test_us06_comparisons.py tests/test_us06_dashboard.py -v
```

Run the full regression suite with:

```bash
python -m pytest -v
```

Using the shared loader and supplied CSVs, the real-data comparison produced 13,857 PREDNISONE reports, 8,189 METHOTREXATE reports, 2,279 overlapping reports and 4,538 reaction terms.

The [product cohort comparison documentation](../../docs/us06_product_cohort_comparison.md) provides the analytical methodology, output contract and detailed validation results.