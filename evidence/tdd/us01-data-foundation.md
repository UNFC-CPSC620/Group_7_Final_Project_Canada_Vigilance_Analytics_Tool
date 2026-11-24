# US-01 data foundation test evidence

The test-first commit is `bba23e7`. Running pytest at that commit failed during
collection because the loader implementation was still absent on the US-01
branch. Before restarting from the shared base, the focused tests also
reproduced four failures against the earlier loader: all three header-only
inputs and the missing public API.

The implementation tests cover schema errors, empty files, normalized IDs,
missing keys, report version selection, orphan links, valid one-to-many
relationships, diagnostic counts, and the public loading API.

Run the fixture tests with `python -m pytest -v`. The
[prepared-file verification](../../docs/data_rules.md#prepared-file-verification)
records the results with the supplied CSVs.
