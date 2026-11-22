# Validation, diagnostics, and age comparison test evidence

| Story | Test cases |
| --- | --- |
| US-01 (#1, #2) | Missing inputs name the source and column. A dirty fixture exercises key normalization, report versions, duplicate child keys, and orphans while retaining valid one-to-many links. |
| US-08 (#15, #16) | The clean fixture emits zero flags. Expected dirty fixture counts agree with the loader, with unit labels in the panel. Filtering the dashboard leaves the dataset-wide counts intact. |
| US-11 (#19) | A dirty fixture includes a converted infant age, an older adult, and an unsupported unit. Filtered age buckets reconcile to the selected report IDs. |

The test-first commit is `2515d89`. Running pytest at that point failed
during collection because the loader and comparison modules were still empty.
The tests were then exercised against their implementations. The tests use
synthetic fixtures. The [prepared-file verification](../../docs/data_rules.md#verification-on-the-supplied-files)
records the real input counts separately.

Run the suite with `python -m pytest -v`.
