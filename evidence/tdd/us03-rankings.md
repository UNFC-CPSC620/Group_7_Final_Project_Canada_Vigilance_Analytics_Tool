# US-03 ranking test evidence

- Red (`47d6c3d`): pytest reported five failures against the ranking stubs.
- Green (`7d7ea0f`): all five ranking tests passed.
- Refactor (`09e2a08`): the ranking functions share one counting routine.
- Chart tests (`73e47ae`): pytest failed to collect the new tests before the
  chart module existed. Both passed once the chart helper was implemented.

The completed branch passed all 17 tests with `python -m pytest -q`.
The ranking fixtures cover duplicate child rows, multiple terms per report,
selected report IDs, blank labels, empty data and ties. Chart fixtures verify
the count labels, Top N and empty results.

Using the shared loader with the supplied CSVs, the smoke test verified
151,004 reports, 856,399 product rows and 631,915 reaction rows. The full
population produced 14,831 named products and 9,194 named reaction terms.
The smoke test also verified that the maximum term count for each ranking
stayed within the selected 100-report cohort.
