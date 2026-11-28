# Sprint 2 Evidence — US-06 Product Cohort Comparison

## 1. User Story

As a safety analyst, I want to compare reaction terms across two selected product cohorts so that I can see how reported patterns differ given the sizes of the two groups.

## 2. Sprint Objective

Deliver a reusable and tested product cohort comparison feature that enables safety analysts to compare reported reaction patterns using distinct report counts and cohort-specific percentages within a common reporting period.

## 3. Business Value Delivered

The functionality enables safety analysts to:

- Compare reported reaction patterns between products with different reporting volumes.
- Interpret reaction counts alongside cohort-specific percentages.
- Identify overlapping reports between selected product cohorts.
- Explore reaction patterns within a common reporting period.
- Avoid misleading comparisons caused by duplicate child records or inappropriate denominators.
- Distinguish unavailable percentages from valid zero percentages.

## 4. Acceptance Criteria Traceability Matrix

| Acceptance Criterion | Implementation | Verification | Status |
|---|---|---|---|
| Display distinct report counts for each product cohort | `compare_product_cohorts()` and dashboard cohort metrics | Synthetic fixtures and real-data comparison | Passed |
| Display distinct reports mentioning each reaction | Shared `rank_reactions()` function | Duplicate reaction records and reaction count tests | Passed |
| Use each cohort's own denominator | `_calculate_percentage()` | Synthetic fixtures with different cohort sizes | Passed |
| Return unavailable results for empty cohorts | NaN analytical output and N/A dashboard formatting | Automated empty-cohort tests, real-data analytical validation and manual dashboard verification | Passed |
| Apply a common date range | Shared cohort selection function | Date boundary and reversed date range tests | Passed |
| Explicitly display applicable filters | Active Comparison Filters section | Manual dashboard filter independence test | Passed |
| Verify reports appearing in both cohorts | Set intersection of distinct report identifiers | Synthetic overlap fixture and real-data comparison | Passed |
| Verify different denominators and empty cohorts using synthetic fixtures | `tests/test_us06_comparisons.py` | Automated analytical tests | Passed |
| Explain cohort overlap and percentage interpretation | Dashboard captions and analytical disclaimer | Manual dashboard inspection | Passed |

## 5. Sprint Deliverables

| Deliverable | Location |
|---|---|
| Product comparison analytics | `canada_vigilance/analytics/comparisons.py` |
| Dashboard preparation | `canada_vigilance/dashboard.py` |
| Interactive comparison interface | `app.py` |
| Analytical tests | `tests/test_us06_comparisons.py` |
| Dashboard preparation tests | `tests/test_us06_dashboard.py` |
| Technical documentation | [US-06 documentation](../../docs/us06_product_cohort_comparison.md) |
| TDD evidence | [US-06 TDD evidence](../tdd/us06-product-comparison.md) |
| Refactoring evidence | [US-06 refactoring evidence](../refactoring/us06-comparison-refactoring.md) |

## 6. Agile Development Practices Applied

### Test-Driven Development

The analytical functionality and dashboard preparation logic were developed using test-first implementation. Tests defined expected behaviour before the corresponding functionality was implemented.

### Incremental Development

The user story was delivered through separate analytical implementation, extended testing, refactoring, dashboard preparation and dashboard integration activities.

### Continuous Testing

Focused unit tests and full regression tests were executed throughout development to detect defects early and verify compatibility with existing functionality.

### Code Reuse

The implementation reused the shared cohort selection and reaction ranking functions rather than introducing competing analytical logic.

### Refactoring

Repeated cohort selection and percentage calculation logic was extracted into reusable helper functions without changing the public interface or analytical behaviour.

## 7. Quality and Testing Results

| Quality Metric | Result |
|---|---:|
| Baseline regression tests before US-06 | 53/53 |
| Product comparison tests | 14/14 |
| Dashboard preparation tests | 8/8 |
| Additional automated tests contributed | 22 |
| Full regression tests at US-06 integration | 75/75 |
| Automated test pass rate | 100% |

## 8. Manual Dashboard Validation

| Scenario | Expected Behaviour | Status |
|---|---|---|
| Compare two different products | Display independent cohort counts and reaction percentages | Passed |
| Change comparison Top-N | Change displayed terms without changing cohort denominators | Passed |
| Select the same product for both cohorts | Identical counts and percentages, with complete cohort overlap | Passed |
| Change the overview product filter | Product comparison remains independent of the overview filter | Passed |
| Select an empty product cohort | Display zero cohort reports, unavailable percentages and an explanatory warning | Passed |
| Apply overview filters returning zero reports | Display an overview warning while keeping the independent product cohort comparison accessible and functional | Passed |

## 9. Key Technical Decisions

- Maintain report-level analytical granularity.
- Reuse shared analytical functions.
- Use independent denominators for each product cohort.
- Permit overlapping cohorts rather than enforce artificial mutual exclusivity.
- Separate analytical calculations from dashboard display preparation.
- Apply Top-N selection after calculating complete reaction comparison results.
- Preserve unavailable percentages instead of replacing them with misleading zero values.

## 10. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Duplicate child records inflate counts | Count distinct REPORT_ID values |
| Incorrect percentage denominators | Calculate percentages independently for each cohort |
| Double-counting overlapping reports | Explicitly calculate and display cohort overlap |
| Division by zero | Return unavailable percentages for empty cohorts |
| Inconsistent comparison periods | Apply a common inclusive date range |
| Unintended filter interactions | Separate comparison product controls from overview filters |
| Misinterpretation as medication safety risk | Display analytical limitations and non-causality guidance |
| Regression in existing functionality | Execute the full automated test suite |

## 11. Sprint Delivery Status

The analytical functionality, automated testing, refactoring and dashboard integration have been implemented and committed to the US-06 feature branch.

The US-06 implementation, automated testing, real-data validation and manual dashboard verification have been completed. Both scenarios identified during peer review have been successfully verified. Final delivery remains subject to reviewer approval, final regression testing and merging into the main branch.

  ![alt text](us06_empty_cohort_verification.png.png) ![alt text](us06_empty_overview_accessibility.png.png)


  ## Peer Review Feedback and Resolution

Following peer review, two additional manual dashboard scenarios were verified using the prepared Canada Vigilance dataset.

### Scenario 1: Empty Overview Results and Comparison Accessibility

**Test configuration:**

- Shared date window: January 1–2, 2024.
- Overview product filter: SODIUM CHLORIDE.
- Overview reaction filter: All reactions.
- Comparison Product A: PREDNISONE.
- Comparison Product B: SODIUM CHLORIDE.

**Observed results:**

- Overview unique reports: 0.
- Drug association records: 0.
- Reaction records: 0.
- An appropriate empty overview warning was displayed.
- The Product Cohort Comparison tab remained accessible and functional.
- Cohort A contained 29 distinct reports despite the empty overview.
- Cohort B contained zero reports.

**Result: PASSED**

The verification confirms that empty overview results do not prevent access to the independent product cohort comparison functionality.

![Empty overview accessibility verification](us06_empty_overview_accessibility.png)

### Scenario 2: Empty-Cohort Dashboard Verification

Using the same shared date window and comparison products, the following results were observed:

| Metric | Observed Result |
|---|---:|
| PREDNISONE distinct reports | 29 |
| SODIUM CHLORIDE distinct reports | 0 |
| Overlapping reports | 0 |
| Available reaction terms | 138 |

The dashboard displayed an explicit warning that Cohort B percentages were unavailable. All displayed Cohort B reaction counts were zero, while percentages were presented as N/A rather than misleading zero percentages.

Cohort A percentages remained correctly calculated using its denominator of 29 distinct reports.

**Result: PASSED**

![Empty-cohort dashboard verification](us06_empty_cohort_verification.png)

### Peer Review Resolution Summary

Both manual dashboard verification scenarios passed. No additional analytical implementation changes were required to address the observed dashboard behaviour.git show origin/feature/us06-product-cohort-comparison:app.py | Select-String -Pattern "st.stop" -Context 8,8

The verification confirms that the comparison remains accessible when overview filters return zero reports and correctly communicates unavailable percentages when a cohort denominator is zero.